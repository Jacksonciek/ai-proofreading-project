// Mock API for the static demo. Mirrors the original Flask endpoints
// (POST /api/proofread/text and POST /api/proofread/document) and their
// response shape, but reads prepared results from data/demo-scenarios.json.
import data from "../../data/demo-scenarios.json";

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export function getScenarios(mode, language) {
  return data.scenarios.filter((s) => s.mode === mode && s.language === language);
}

function findScenario(id) {
  const scenario = data.scenarios.find((s) => s.id === id);
  if (!scenario) throw new Error(`Unknown demo scenario: ${id}`);
  return scenario;
}

// Equivalent of POST /api/proofread/text
export async function proofreadText(scenarioId) {
  await delay(400);
  const scenario = findScenario(scenarioId);
  return {
    status: "PROOF-OK",
    message: "Successfully edited text!",
    response: scenario.output,
  };
}

// Equivalent of POST /api/proofread/document
export async function proofreadDocument(scenarioId) {
  await delay(500);
  const scenario = findScenario(scenarioId);
  return {
    status: "PROOF-OK",
    message: "Successfully edited the following files",
    response: [{ filename: scenario.label, result: scenario.output }],
  };
}
