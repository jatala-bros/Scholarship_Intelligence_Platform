import { titleCase } from "@/lib/format";
export function StatusPill({ value }: { value: string }) { return <span className={`status-pill status-${value.toLowerCase()}`}>{titleCase(value)}</span>; }