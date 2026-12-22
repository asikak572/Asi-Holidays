import { Link } from "react-router-dom";
import { useDocumentTitle } from "../hooks";

export const TOOLS = [
  ["Find your travel style", "/quiz", "Answer a short quiz about how you like to travel."],
  ["Search by length and budget", "/find", "Start from your number of days and your budget."],
  ["Estimate a trip cost", "/cost-simulator", "Get a rough idea of cost before you ask for a quote."],
  ["Plan a group trip", "/rooms/new", "Plan together with everyone who is travelling."],
  ["Plan a long weekend", "/leave-planner", "Make the most of your leave days."],
];

export function ToolCards({ tools }) {
  return (
    <div className="kinds">
      {tools.map(([name, to, text]) => (
        <Link key={to} to={to} className="kind tool"><h3>{name}</h3><p>{text}</p></Link>
      ))}
    </div>
  );
}

export default function PlanningTools() {
  useDocumentTitle("Planning tools", "Tools to help you plan your holiday.");
  return (
    <div className="wrap section">
      <h1>Plan your trip</h1>
      <p>Pick the tool that fits where you are.</p>
      <div className="kinds">
        <Link to="/rooms/new" className="kind tool">
          <h3>Plan a group trip</h3>
          <p>Plan together with everyone who is travelling.</p>
        </Link>
      </div>
    </div>
  );
}
