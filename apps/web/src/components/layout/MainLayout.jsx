import { Navbar } from "./Navbar";
import { Footer } from "./Footer";
const MainLayout = ({ children }) => {
  return <div className="flex flex-col min-h-screen">
      <Navbar />
      <main className="flex-1 flex flex-col">
        {children}
      </main>
      <Footer />
    </div>;
};
export {
  MainLayout
};
