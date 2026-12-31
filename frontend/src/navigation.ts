import {
  Activity,
  ArrowLeftRight,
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
  UsersRound,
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
  },
  {
    path: "/training",
    name: "Training",
    icon: BrainCircuit,
    group: "Learning",
  },
  {
    path: "/inspector",
    name: "Inspector",
    icon: Network,
    group: "Learning",
  },
  {
    path: "/predictions",
    name: "Predictions",
    icon: Crosshair,
    group: "Learning",
  },
  {
    path: "/experiments",
    name: "Experiments",
    icon: History,
    group: "Learning",
  },
  {
    path: "/models",
    name: "Models",
    icon: Archive,
    group: "Learning",
  },
  {
    path: "/simulation",
    name: "Simulation",
    icon: Boxes,
    group: "Interaction",
  },
  {
    path: "/arena",
    name: "Self-play",
    icon: Swords,
    group: "Interaction",
  },
  { path: "/transfer", name: "Transfer", icon: ArrowLeftRight, group: "Evidence" },
  { path: "/teams", name: "Teams", icon: UsersRound, group: "Interaction" },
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
