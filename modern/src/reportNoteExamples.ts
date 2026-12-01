/** Editable starters share the backend's installed template assets. */
import history from "../backend/reporting/templates/starters/history.html.j2?raw";
import facing from "../backend/reporting/templates/starters/facing.html.j2?raw";

export const historyNotesStructure = history.trim();
export const facingPageStructure = facing.trim();
