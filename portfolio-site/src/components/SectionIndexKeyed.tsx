"use client";
import { usePathname } from "next/navigation";
import { SectionIndex } from "./SectionIndex";
export function SectionIndexKeyed() { return <SectionIndex key={usePathname()} />; }
