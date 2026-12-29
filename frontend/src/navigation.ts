import {
  Activity,
  Archive,
  Boxes,
  BrainCircuit,
  ChartNoAxesCombined,
  Crosshair,
  Database,
  FolderGit2,
  HardDrive,
  History,
  LayoutGrid,
  Layers,
  Map as MapIcon,
  Network,
  Settings2,
  Swords,
  Users,
  type LucideIcon,
} from "lucide-react";
export type Route = {
  path: string;
  name: string;
  group: string;
  icon: LucideIcon;
  phase?: number;
  reason?: string;
};
export const routes: Route[] = [
  { path: "/", name: "Overview", icon: LayoutGrid, group: "Workspace" },
  { path: "/jobs", name: "Jobs", icon: Layers, group: "Workspace" },
  { path: "/hardware", name: "Hardware", icon: Activity, group: "Monitor" },
  { path: "/storage", name: "Storage", icon: HardDrive, group: "Monitor" },
  { path: "/project", name: "Project", icon: FolderGit2, group: "Monitor" },
  { path: "/settings", name: "Settings", icon: Settings2, group: "Preferences" },
  {
    path: "/datasets",
    name: "Datasets",
    icon: Database,
    group: "Evidence",
    phase: 3,
    reason:
      "Import needs a reviewed source and an integrity record. No replay data has been imported.",
  },
  {
    path: "/players",
    name: "Players",
    icon: Users,
    group: "Evidence",
    phase: 4,
    reason: "Player comparisons need a permitted replay and verified player identifiers.",
  },
  {
    path: "/maps",
    name: "Maps",
    icon: MapIcon,
    group: "Evidence",
    phase: 4,
    reason: "Map views need parsed positions and a validated coordinate system.",
  },
  {
    path: "/training",
    name: "Training",
    icon: BrainCircuit,
    group: "Learning",
    phase: 7,
    reason: "Training requires a frozen dataset, reference controls and a recovery plan.",
  },
  {
    path: "/inspector",
    name: "Inspector",
    icon: Network,
    group: "Learning",
    phase: 7,
    reason: "Layer inspection requires a verified model and a recorded forward pass.",
  },
  {
    path: "/predictions",
    name: "Predictions",
    icon: Crosshair,
    group: "Learning",
    phase: 6,
    reason: "Prediction review requires forecasts committed before the answers are revealed.",
  },
  {
    path: "/experiments",
    name: "Experiments",
    icon: History,
    group: "Learning",
    phase: 7,
    reason:
      "Experiment history starts with the first registered comparison. Diagnostic jobs are listed separately.",
  },
  {
    path: "/models",
    name: "Models",
    icon: Archive,
    group: "Learning",
    phase: 7,
    reason: "The model registry needs verified weights and a compatible data version.",
  },
  {
    path: "/simulation",
    name: "Simulation",
    icon: Boxes,
    group: "Interaction",
    phase: 9,
    reason: "Simulation requires an original environment with repeatable steps.",
  },
  {
    path: "/arena",
    name: "Self-play",
    icon: Swords,
    group: "Interaction",
    phase: 11,
    reason: "Self-play needs an original environment and two verified policies.",
  },
];
export function routeFor(path: string): Route {
  return (
    routes.find((route) => route.path === path) ?? {
      path,
      name: "Page unavailable",
      group: "Workspace",
      icon: ChartNoAxesCombined,
      reason: "This address does not match a workspace.",
    }
  );
}
export const known = (path: string) => routes.some((route) => route.path === path);
