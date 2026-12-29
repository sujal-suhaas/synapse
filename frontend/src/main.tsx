import { createRoot } from "react-dom/client";
import { Pairing } from "./Pairing";
import { Shell, Unavailable } from "./Shell";
import { useConsole } from "./connection";
import { Jobs } from "./operations/Jobs";
import { Settings } from "./operations/Settings";
import { Overview, Project } from "./operations/Home";
import "./base.css";
import "./operations/operations.css";

function App() {
  const service = useConsole();
  const info = service.snapshot;
  if (!info || !service.session) return <Pairing service={service} />;
  const workspace = { service, info };
  return (
    <Shell {...workspace}>
      {(route) => {
        switch (route.path) {
          case "/":
            return <Overview {...workspace} />;
          case "/jobs":
            return <Jobs {...workspace} />;
          case "/settings":
            return <Settings {...workspace} />;
          case "/project":
            return <Project />;
          default:
            return <Unavailable route={route} />;
        }
      }}
    </Shell>
  );
}
const root = document.getElementById("root");
if (!root) throw new Error("The local console entry point is missing.");
createRoot(root).render(<App />);
