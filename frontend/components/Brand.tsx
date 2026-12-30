import Link from "next/link";
import { GraduationCap } from "lucide-react";
export function Brand({ light = false }: { light?: boolean }) { return <Link href="/" className={`brand ${light ? "brand-light" : ""}`}><span className="brand-mark"><GraduationCap size={21}/></span><span>scholar<span className="brand-accent">wise</span></span></Link>; }