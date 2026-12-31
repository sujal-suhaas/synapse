import { createRoot } from "react-dom/client";
import { Pairing } from "./Pairing";
import { Shell, Unavailable } from "./Shell";
import { useConsole } from "./connection";
import { Datasets } from "./datasets/Datasets";
import { Learning } from "./training/Learning";
import { Transfer } from "./experiments/Transfer";
import { Teams } from "./arena/Teams";
import { Arena } from "./arena/Arena";
import { Lab } from "./simulation/Lab";
import { Maps } from "./maps/Maps";
import { Jobs, type Workspace } from "./operations/Jobs";
import { Settings } from "./operations/Settings";
import { Storage } from "./operations/Storage";
import { Project } from "./operations/Home";
import { Alerts, Overview, HardwareView } from "./operations/Hardware";
import { useHardware } from "./operations/data";
import "./base.css";
import "./operations/operations.css";
import "./operations/monitor.css";
import "./operations/inventory.css";
import "./datasets/datasets.css";

function App() {
  const service = useConsole();
  const info = service.snapshot;
  if (!info || !service.session) return <Pairing service={service} />;
  return <Dashboard service={service} info={info} />;
}
function Dashboard(workspace: Workspace) {
  const readings = useHardware(workspace.service.state === "connected");
  return (
    <Shell {...workspace} notices={<Alerts info={workspace.info} readings={readings} />}>
      {(route) => {
        switch (route.path) {
          case "/":
            return <Overview {...workspace} readings={readings} />;
          case "/hardware":
            return <HardwareView {...workspace} readings={readings} />;
          case "/datasets":
            return <Datasets {...workspace} />;
          case "/training":
          case "/predictions":
          case "/models":
          case "/experiments":
          case "/inspector":
            return <Learning service={workspace.service} page={route.name} key={route.path} />;
          case "/transfer":
            return <Transfer />;
          case "/teams":
            return <Teams />;
          case "/arena":
            return <Arena />;
          case "/simulation":
            return <Lab service={workspace.service} />;
          case "/maps":
            return <Maps online={workspace.service.state === "connected"} />;
          case "/jobs":
            return <Jobs {...workspace} />;
          case "/settings":
            return <Settings {...workspace} />;
          case "/storage":
            return <Storage {...workspace} />;
          case "/project":
            return <Project {...workspace} />;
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
