importScripts("pyodide.js");

async function setup() {
  const py = await loadPyodide({indexURL: new URL(".", self.location.href).href});
  await py.loadPackage(["lxml", "typing-extensions"]);
  const response = await fetch("importer.zip");
  if (!response.ok) throw Error("importer.zip");
  py.unpackArchive(await response.arrayBuffer(), "zip");
  py.runPython(`
import json
from importer import parse_pair

def read_files(plan, schedule):
    try:
        result = parse_pair(plan.to_bytes(), schedule.to_bytes())
    except ValueError as exc:
        result = {"error": str(exc)}
    return json.dumps(result)
`);
  return py.globals.get("read_files");
}

const ready = setup();
self.onmessage = async ({data}) => {
  try {
    const read = await ready;
    const result = read(new Uint8Array(data.plan), new Uint8Array(data.schedule));
    postMessage(JSON.parse(result));
  } catch (error) {
    console.error(error);
    postMessage({failed: true});
  }
};
