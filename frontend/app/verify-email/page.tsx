"use client";
import Link from "next/link";
import { Suspense, useEffect,useState } from "react";
import { useSearchParams } from "next/navigation";
import { Brand } from "@/components/Brand";
import { api } from "@/lib/api";
function VerifyEmailContent(){const params=useSearchParams();const [message,setMessage]=useState("Verifying your email…");const [error,setError]=useState("");useEffect(()=>{const token=params.get("token");if(!token){setError("The verification link is missing its token.");return;}api("/auth/verify-email",{method:"POST",body:JSON.stringify({token})}).then(()=>setMessage("Your email is verified. You can now sign in.")).catch(e=>setError(e instanceof Error?e.message:"Verification failed"));},[params]);return <div className="auth-page"><section className="auth-visual"><Brand light/><div className="auth-message"><p className="page-kicker" style={{color:"#9bd2bd"}}>Email verification</p><h1>A verified account helps keep your workspace secure.</h1></div><div className="auth-quote">ScholarWise · Scholarship Intelligence Platform</div></section><section className="auth-form-side"><div className="auth-form"><h2>Verify your email</h2>{error?<div className="notice notice-error">{error}</div>:<div className="notice notice-success">{message}</div>}<Link href="/login" className="btn btn-primary">Continue to sign in</Link></div></section></div>}

export default function VerifyEmailPage(){return <Suspense fallback={<div className="auth-form-side">Verifying email…</div>}><VerifyEmailContent/></Suspense>; }