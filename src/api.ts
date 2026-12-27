export type Check = {
  id: string;
  seconds: number;
  provider: string;
  source: string;
  downloadIssue: boolean;
  backupSeconds: number;
  cost: number;
};
export type Msg = { id: string; checkId: string; text: string };
export type Sample = {
  checks: Check[];
  messages: Msg[];
  store: string;
  flow: string;
  external: boolean;
};
export type Prediction = {
  model: string;
  category: string;
  evidence: string;
  confidence: number;
};
export type Result = Prediction & {
  review?: {
    available: boolean;
    category?: string;
    evidence?: string;
    question?: string;
    model?: string;
  };
  reason: string;
  action: string;
  check: Check | null;
  status: string;
  runId: string;
};
export type Guide = {
  messages: (Msg & Prediction)[];
  late: string[];
  silent: string[];
  downloads: string[];
  model: string;
  finding: {
    provider: string;
    source: string;
    count: number;
    exposures: number;
    priority: string;
  };
};
export type Scenario = {
  eligible: number;
  baseline: number;
  after: number;
  attempts: number;
  recovered: number;
  extraCost: number;
  remaining: number;
  lateIds: string[];
  recoveredIds: string[];
  attemptedIds: string[];
};
export type Task = {owner:string,date:string,status:string,result:string}
export type Decision = {
  task?:Task; previous?:Task[]; reused?:boolean;
  id: string;
  inputs: { choice: string; budget: number; ceiling?:number|null; audit?:{source:string; advice:string; runId:string; late:number; silent:number; downloads:number; reference:string; model:string} };
  outputs: Scenario;
  created_at: string;
};
export const money = (n: number) =>
  Math.round(n).toLocaleString("es-CO") + " COP";
export const pct = (n: number) => (n / 2).toLocaleString("es-CO") + " %";
export const label: Record<string, string> = {
  demora: "Demora",
  descarga: "Descarga",
  incierto: "Sin clasificar",
  otro: "Otro tema",
};
export async function api<T>(path: string, data?: unknown): Promise<T> {
  const res = await fetch(
    "/api/" + path,
    data
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(data),
        }
      : {},
  );
  if (!res.headers.get("content-type")?.includes("application/json"))
    throw Error("Comprueba que el servidor de PRISM esté activo.");
  const body = await res.json();
  if (!res.ok) throw Error(body.error || "No se pudo completar la operación.");
  return body;
}
export function download(name: string, content: string) {
  const url = URL.createObjectURL(
    new Blob([content], { type: "text/plain;charset=utf-8" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 3000);
}
