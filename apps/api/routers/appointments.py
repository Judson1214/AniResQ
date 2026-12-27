import logging
import math
from datetime import datetime, timezone
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from supabase_config import supabase
from auth import get_current_user, get_optional_user
from errors import map_db_error
from data.virudhunagar_clinics import VIRUDHUNAGAR_CLINICS
from data.first_aid_guides import get_first_aid_guidance
from .notifications import create_system_notification
from .audit import log_audit_event

router = APIRouter(prefix="/api/appointments", tags=["appointments"])
logger = logging.getLogger("appointments")

VALID_APPOINTMENT_TYPES = {
    "RESCUE_EMERGENCY",
    "ROUTINE_CHECKUP",
    "VACCINATION",
    "SURGERY",
    "FOLLOW_UP",
}

VALID_APPOINTMENT_STATUSES = {
    "REQUESTED",
    "CONFIRMED",
    "COMPLETED",
    "CANCELLED",
}

class AppointmentCreate(BaseModel):
    vetId: str
    petName: str
    species: str = "DOG"
    animalId: Optional[str] = None
    rescueId: Optional[str] = None
    appointmentDate: str  # YYYY-MM-DD
    appointmentTime: str  # HH:MM
    type: str = "ROUTINE_CHECKUP"
    reason: str
    notes: Optional[str] = None

class AppointmentStatusUpdate(BaseModel):
    status: str
    diagnosis: Optional[str] = None
    prescriptions: Optional[str] = None
    notes: Optional[str] = None

class AppointmentResponse(BaseModel):
    id: str
    vetId: str
    vetName: Optional[str] = None
    vetEmail: Optional[str] = None
    vetClinicAddress: Optional[str] = None
    bookedBy: Optional[str] = None
    bookedByName: Optional[str] = None
    petName: str
    species: str
    animalId: Optional[str] = None
    rescueId: Optional[str] = None
    appointmentDate: str
    appointmentTime: str
    type: str
    status: str
    reason: str
    diagnosis: Optional[str] = None
    prescriptions: Optional[str] = None
    notes: Optional[str] = None
    createdAt: str
    updatedAt: Optional[str] = None

class VetDirectoryResponse(BaseModel):
    id: str
    displayName: str
    email: str
    phone: Optional[str] = ""
    address: Optional[str] = ""
    bio: Optional[str] = ""
    avatarUrl: Optional[str] = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    serviceRadiusKm: int = 15
    distanceKm: Optional[float] = None


class ClinicDirectoryResponse(VetDirectoryResponse):
    doctorName: Optional[str] = None
    clinicName: Optional[str] = None
    specialty: Optional[str] = None
    city: Optional[str] = None
    is24x7: bool = False
    isSample: bool = False
    isVerified: bool = True


class FirstAidResponse(BaseModel):
    species: str
    severity: str
    title: str
    urgencyLabel: str
    safetyFirst: str
    immediateSteps: List[str]
    dos: List[str]
    donts: List[str]
    disclaimer: str

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate Great-Circle distance between two points in kilometers."""
    r = 6371.0  # Earth's radius in km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return round(r * c, 2)

def map_appointment(row: dict, vet_info: Optional[dict] = None, user_info: Optional[dict] = None) -> dict:
    return {
        "id": row["id"],
        "vetId": row["vet_id"],
        "vetName": vet_info.get("display_name") if vet_info else row.get("vet_name"),
        "vetEmail": vet_info.get("email") if vet_info else row.get("vet_email"),
        "vetClinicAddress": vet_info.get("address") if vet_info else row.get("vet_address"),
        "bookedBy": row.get("booked_by"),
        "bookedByName": user_info.get("display_name") if user_info else row.get("booked_by_name"),
        "petName": row.get("pet_name") or "Animal",
        "species": row.get("species") or "DOG",
        "animalId": row.get("animal_id"),
        "rescueId": row.get("rescue_id"),
        "appointmentDate": str(row.get("appointment_date") or ""),
        "appointmentTime": str(row.get("appointment_time") or ""),
        "type": row.get("type") or "ROUTINE_CHECKUP",
        "status": row.get("status") or "REQUESTED",
        "reason": row.get("reason") or "",
        "diagnosis": row.get("diagnosis"),
        "prescriptions": row.get("prescriptions"),
        "notes": row.get("notes"),
        "createdAt": row.get("created_at") or "",
        "updatedAt": row.get("updated_at"),
    }

# -----------------------------------------------------------------------------
# 1. Public Veterinarian Directory (with optional Haversine distance)
# -----------------------------------------------------------------------------
@router.get("/vets", response_model=List[VetDirectoryResponse])
def get_accredited_vets(
    latitude: Optional[float] = Query(None, ge=-90.0, le=90.0),
    longitude: Optional[float] = Query(None, ge=-180.0, le=180.0),
    limit: int = Query(default=30, ge=1, le=100),
    user: Optional[dict] = Depends(get_optional_user),
):
    """
    Returns accredited veterinarians with contact info and clinic locations.
    If GPS coordinates are provided, computes spatial Haversine distance and sorts by proximity.
    """
    try:
        res = (
            supabase.table("users")
            .select("id, display_name, email, phone, address, bio, avatar_url, latitude, longitude, service_radius_km")
            .eq("role", "VET")
            .order("display_name")
            .limit(limit)
            .execute()
        )
        vets = []
        for r in res.data or []:
            v_lat = float(r["latitude"]) if r.get("latitude") is not None else None
            v_lon = float(r["longitude"]) if r.get("longitude") is not None else None
            dist = None
            if latitude is not None and longitude is not None and v_lat is not None and v_lon is not None:
                dist = haversine_distance(latitude, longitude, v_lat, v_lon)

            vets.append({
                "id": r["id"],
                "displayName": r.get("display_name") or "Veterinary Specialist",
                "email": r.get("email") or "",
                "phone": r.get("phone") or "",
                "address": r.get("address") or "",
                "bio": r.get("bio") or "",
                "avatarUrl": r.get("avatar_url") or "",
                "latitude": v_lat,
                "longitude": v_lon,
                "serviceRadiusKm": r.get("service_radius_km") or 15,
                "distanceKm": dist,
            })

        if latitude is not None and longitude is not None:
            vets.sort(key=lambda x: (x["distanceKm"] is None, x["distanceKm"] or 999999))

        return vets
    except Exception as e:
        logger.error(f"Error retrieving veterinarian directory: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve veterinarian directory")


@router.get("/clinics", response_model=List[ClinicDirectoryResponse])
def get_clinics_directory(
    latitude: Optional[float] = Query(None, ge=-90.0, le=90.0),
    longitude: Optional[float] = Query(None, ge=-180.0, le=180.0),
    emergency_only: bool = Query(default=False),
    include_verified: bool = Query(default=True),
    limit: int = Query(default=30, ge=1, le=100),
    user: Optional[dict] = Depends(get_optional_user),
):
    """
    Returns both verified in-app veterinarians and curated Virudhunagar sample clinics/hospitals.
    Computes real-time Haversine distance when GPS coordinates are provided.
    """
    clinics = []

    if include_verified:
        try:
            res = (
                supabase.table("users")
                .select("id, display_name, email, phone, address, bio, avatar_url, latitude, longitude, service_radius_km")
                .eq("role", "VET")
                .order("display_name")
                .limit(limit)
                .execute()
            )
            for r in res.data or []:
                v_lat = float(r["latitude"]) if r.get("latitude") is not None else None
                v_lon = float(r["longitude"]) if r.get("longitude") is not None else None
                dist = (
                    haversine_distance(latitude, longitude, v_lat, v_lon)
                    if latitude is not None and longitude is not None and v_lat is not None and v_lon is not None
                    else None
                )
                clinics.append({
                    "id": r["id"],
                    "displayName": r.get("display_name") or "Veterinary Specialist",
                    "doctorName": r.get("display_name") or "Veterinary Specialist",
                    "clinicName": None,
                    "specialty": "Verified Partner Veterinarian",
                    "email": r.get("email") or "",
                    "phone": r.get("phone") or "",
                    "address": r.get("address") or "",
                    "city": None,
                    "bio": r.get("bio") or "",
                    "avatarUrl": r.get("avatar_url") or "",
                    "latitude": v_lat,
                    "longitude": v_lon,
                    "serviceRadiusKm": r.get("service_radius_km") or 15,
                    "distanceKm": dist,
                    "is24x7": False,
                    "isSample": False,
                    "isVerified": True,
                })
        except Exception as e:
            logger.warning(f"Failed to query verified vets for clinics directory: {e}")

    for item in VIRUDHUNAGAR_CLINICS:
        if emergency_only and not item.get("is24x7"):
            continue
        c_lat = item.get("latitude")
        c_lon = item.get("longitude")
        dist = (
            haversine_distance(latitude, longitude, c_lat, c_lon)
            if latitude is not None and longitude is not None and c_lat is not None and c_lon is not None
            else None
        )
        clinics.append({
            **item,
            "avatarUrl": "",
            "distanceKm": dist,
        })

    if latitude is not None and longitude is not None:
        clinics.sort(key=lambda x: (x["distanceKm"] is None, x["distanceKm"] or 999999, x["isSample"]))
    else:
        clinics.sort(key=lambda x: (x["isSample"], not x["is24x7"], x["displayName"]))

    return clinics[:limit]


@router.get("/first-aid", response_model=FirstAidResponse)
def get_first_aid_tips(
    species: str = Query(default="DOG"),
    severity: str = Query(default="HIGH"),
):
    """
    Returns deterministic, species- and severity-aware first-aid stabilization guidance.
    """
    return get_first_aid_guidance(species=species, severity=severity)

# -----------------------------------------------------------------------------
# 2. List Appointments (Role-Aware)
# -----------------------------------------------------------------------------
@router.get("/", response_model=List[AppointmentResponse])
def get_appointments(
    vetId: Optional[str] = None,
    bookedBy: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: dict = Depends(get_current_user),
):
    try:
        user_role = user.get("role", "CITIZEN")
        uid = user["uid"]

        query = supabase.table("vet_appointments").select("*")

        if user_role == "VET":
            # Veterinarian sees appointments booked with them
            query = query.eq("vet_id", uid)
        elif user_role == "ADMIN":
            # Admins can filter by specific vet or citizen
            if vetId:
                query = query.eq("vet_id", vetId)
            if bookedBy:
                query = query.eq("booked_by", bookedBy)
        else:
            # Citizens/Rescuers/Shelters see only appointments they booked
            query = query.eq("booked_by", uid)

        if status:
            query = query.eq("status", status.upper())

        res = query.order("appointment_date", desc=True).order("appointment_time", desc=True).range(offset, offset + limit - 1).execute()
        rows = res.data or []

        # Batch-fetch referenced vet and user display names
        vet_ids = list({r["vet_id"] for r in rows if r.get("vet_id")})
        booked_by_ids = list({r["booked_by"] for r in rows if r.get("booked_by")})
        user_map = {}

        all_user_ids = list(set(vet_ids + booked_by_ids))
        if all_user_ids:
            try:
                u_res = supabase.table("users").select("id, display_name, email, address").in_("id", all_user_ids).execute()
                for u in u_res.data or []:
                    user_map[u["id"]] = u
            except Exception as u_err:
                logger.warning(f"Failed to batch-fetch appointment user details: {u_err}")

        return [map_appointment(r, user_map.get(r.get("vet_id")), user_map.get(r.get("booked_by"))) for r in rows]
    except Exception as e:
        err_msg = str(e).lower()
        if "pgrst205" in err_msg or "42p01" in err_msg or "vet_appointments" in err_msg and "schema cache" in err_msg:
            logger.warning(f"vet_appointments table not yet migrated; returning empty list: {e}")
            return []
        logger.error(f"Error fetching appointments: {e}")
        raise map_db_error(e, "fetching appointments")

# -----------------------------------------------------------------------------
# 3. Book a New Veterinary Appointment
# -----------------------------------------------------------------------------
@router.post("/", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
def create_appointment(
    payload: AppointmentCreate,
    user: dict = Depends(get_current_user),
):
    target_type = payload.type.upper()
    if target_type not in VALID_APPOINTMENT_TYPES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid appointment type '{payload.type}'. Must be one of {sorted(VALID_APPOINTMENT_TYPES)}",
        )

    try:
        # 1. Validate that the chosen practitioner is an accredited VET
        vet_check = supabase.table("users").select("id, display_name, role, email").eq("id", payload.vetId).execute()
        if not vet_check.data or vet_check.data[0].get("role") != "VET":
            raise HTTPException(status_code=404, detail="Selected veterinarian not found or is not accredited")
        vet_record = vet_check.data[0]

        # 2. Check for active slot collision
        existing_slot = (
            supabase.table("vet_appointments")
            .select("id")
            .eq("vet_id", payload.vetId)
            .eq("appointment_date", payload.appointmentDate)
            .eq("appointment_time", payload.appointmentTime)
            .in_("status", ["REQUESTED", "CONFIRMED"])
            .execute()
        )
        if existing_slot.data:
            raise HTTPException(
                status_code=409,
                detail="This time slot is already reserved for the selected veterinarian. Please select an alternate time.",
            )

        now_iso = datetime.now(timezone.utc).isoformat()
        new_appointment = {
            "vet_id": payload.vetId,
            "booked_by": user["uid"],
            "pet_name": payload.petName,
            "species": payload.species.upper(),
            "animal_id": payload.animalId,
            "rescue_id": payload.rescueId,
            "appointment_date": payload.appointmentDate,
            "appointment_time": payload.appointmentTime,
            "type": target_type,
            "status": "REQUESTED",
            "reason": payload.reason,
            "notes": payload.notes,
            "created_at": now_iso,
        }

        res = supabase.table("vet_appointments").insert(new_appointment).execute()
        if not res.data:
            raise HTTPException(status_code=500, detail="Failed to create appointment")
        app_data = res.data[0]

        # 3. Notify the Veterinarian of a new appointment booking
        try:
            create_system_notification(
                user_id=payload.vetId,
                notif_type="VET_APPOINTMENT",
                title=f"New Appointment Request: {payload.petName}",
                message=f"{user.get('display_name', 'A citizen')} requested a {target_type.replace('_', ' ').title()} on {payload.appointmentDate} at {payload.appointmentTime}.",
                related_entity_id=app_data["id"],
                related_entity_type="VET_APPOINTMENT",
            )
        except Exception as notif_err:
            logger.warning(f"Failed to dispatch appointment notification to vet: {notif_err}")

        # 4. Audit Log
        try:
            log_audit_event(
                action="CREATE",
                entity_type="VET_APPOINTMENT",
                entity_id=app_data["id"],
                performed_by=user["uid"],
                new_value={"vet_id": payload.vetId, "type": target_type, "date": payload.appointmentDate},
            )
        except Exception:
            pass

        return map_appointment(app_data, vet_record, user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error booking appointment: {e}")
        raise map_db_error(e, "booking appointment")

# -----------------------------------------------------------------------------
# 4. Update Appointment Status / Submit Diagnosis (Vets & Admins)
# -----------------------------------------------------------------------------
@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
def update_appointment_status(
    appointment_id: str,
    payload: AppointmentStatusUpdate,
    user: dict = Depends(get_current_user),
):
    target_status = payload.status.upper()
    if target_status not in VALID_APPOINTMENT_STATUSES:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid status '{payload.status}'. Must be one of {sorted(VALID_APPOINTMENT_STATUSES)}",
        )

    try:
        existing = supabase.table("vet_appointments").select("*").eq("id", appointment_id).execute()
        if not existing.data:
            raise HTTPException(status_code=404, detail="Appointment not found")
        app_record = existing.data[0]

        user_role = user.get("role", "CITIZEN")
        uid = user["uid"]
        is_vet = uid == app_record.get("vet_id")
        is_owner = uid == app_record.get("booked_by")
        is_admin = user_role == "ADMIN"

        # Permission check:
        # - Vets and Admins can CONFIRM, COMPLETE, or CANCEL.
        # - Citizens can only CANCEL their own REQUESTED appointment.
        if not (is_vet or is_admin):
            if is_owner and target_status == "CANCELLED":
                if app_record.get("status") not in ("REQUESTED", "CONFIRMED"):
                    raise HTTPException(status_code=400, detail="Cannot cancel a completed or already cancelled appointment")
            else:
                raise HTTPException(status_code=403, detail="Forbidden: You do not have permission to modify this appointment")

        update_fields = {"status": target_status, "updated_at": datetime.now(timezone.utc).isoformat()}
        if payload.diagnosis is not None:
            update_fields["diagnosis"] = payload.diagnosis
        if payload.prescriptions is not None:
            update_fields["prescriptions"] = payload.prescriptions
        if payload.notes is not None:
            update_fields["notes"] = payload.notes

        res = supabase.table("vet_appointments").update(update_fields).eq("id", appointment_id).execute()
        if not res.data:
            raise HTTPException(status_code=500, detail="Failed to update appointment")
        updated_data = res.data[0]

        # If appointment is marked COMPLETED and linked to an animal, cascade health records
        if target_status == "COMPLETED" and app_record.get("animal_id"):
            try:
                anim_update = {"health_status": "RECOVERING"}
                if payload.diagnosis:
                    anim_update["special_needs"] = f"Clinical assessment: {payload.diagnosis[:250]}"
                supabase.table("animals").update(anim_update).eq("id", app_record["animal_id"]).execute()
            except Exception as anim_err:
                logger.warning(f"Failed to cascade appointment completion to animal profile: {anim_err}")

        # Notify the pet owner / rescuer
        booked_by = app_record.get("booked_by")
        if booked_by:
            try:
                create_system_notification(
                    user_id=booked_by,
                    notif_type="VET_APPOINTMENT",
                    title=f"Appointment {target_status.title()}: {app_record.get('pet_name')}",
                    message=f"Your veterinary appointment on {app_record.get('appointment_date')} was updated to {target_status.title()}.",
                    related_entity_id=appointment_id,
                    related_entity_type="VET_APPOINTMENT",
                )
            except Exception as notif_err:
                logger.warning(f"Failed to dispatch notification to citizen: {notif_err}")

        # Audit Log
        try:
            log_audit_event(
                action="UPDATE_STATUS",
                entity_type="VET_APPOINTMENT",
                entity_id=appointment_id,
                performed_by=uid,
                old_value={"status": app_record.get("status")},
                new_value={"status": target_status},
            )
        except Exception:
            pass

        return map_appointment(updated_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating appointment {appointment_id}: {e}")
        raise map_db_error(e, "updating appointment")
