import React from "react";
import Link from "next/link";
import { ScamnexLogo } from "@/components/brand/ScamnexLogo";

export function PublicFooter() {
  return (
    <footer className="border-t border-slate-200 dark:border-[#1A2E4B] bg-white dark:bg-[#07111F] mt-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 grid grid-cols-1 md:grid-cols-4 gap-8">
        <div className="md:col-span-1 space-y-3">
          <ScamnexLogo size="sm" showTagline />
          <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
            Explainable AI scam intelligence and digital protection built for everyday citizens, with focused safeguards for Indian digital payment and messaging vectors.
          </p>
        </div>

        <div>
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white mb-3">
            Platform
          </h3>
          <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-400">
            <li><Link href="/scanner" className="hover:text-[#16D9F5]">Universal Scanner</Link></li>
            <li><Link href="/how-it-works" className="hover:text-[#16D9F5]">How SCAMNEX Works</Link></li>
            <li><Link href="/threat-intelligence" className="hover:text-[#16D9F5]">Threat Intelligence</Link></li>
            <li><Link href="/scam-library" className="hover:text-[#16D9F5]">India Scam Library</Link></li>
          </ul>
        </div>

        <div>
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white mb-3">
            Company & Legal
          </h3>
          <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-400">
            <li><Link href="/about" className="hover:text-[#16D9F5]">About SCAMNEX</Link></li>
            <li><Link href="/contact" className="hover:text-[#16D9F5]">Contact</Link></li>
            <li><Link href="/privacy" className="hover:text-[#16D9F5]">Privacy Policy</Link></li>
            <li><Link href="/terms" className="hover:text-[#16D9F5]">Terms & Conditions</Link></li>
          </ul>
        </div>

        <div>
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-900 dark:text-white mb-3">
            Official India Helplines
          </h3>
          <ul className="space-y-2 text-xs text-slate-600 dark:text-slate-400">
            <li>Financial Cyber Fraud Helpline: <strong className="text-[#FF5263]">1930</strong></li>
            <li>
              Reporting Portal:{" "}
              <a href="https://cybercrime.gov.in/" target="_blank" rel="noreferrer" className="text-[#16D9F5] hover:underline">
                cybercrime.gov.in
              </a>
            </li>
            <li>
              RBI Consumer Guidance:{" "}
              <a href="https://www.rbi.org.in/" target="_blank" rel="noreferrer" className="text-[#16D9F5] hover:underline">
                rbi.org.in
              </a>
            </li>
            <li className="pt-1">
              <Link href="/emergency" className="text-[#FF5263] font-semibold hover:underline">
                Open Immediate Response Assistant →
              </Link>
            </li>
          </ul>
        </div>
      </div>

      <div className="border-t border-slate-200 dark:border-[#1A2E4B] py-5 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-500 dark:text-slate-400">
        <span>© {new Date().getFullYear()} SCAMNEX Digital Safety Platform.</span>
        <span>Disclaimer: &ldquo;No Known Threat Detected&rdquo; is not a guarantee of absolute safety.</span>
      </div>
    </footer>
  );
}
