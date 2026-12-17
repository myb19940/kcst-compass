"use client";

import { useActionState } from "react";
import type { FormState } from "@/app/[locale]/actions";

export function AddForm({
  action,
  submitLabel,
  messages,
  children,
}: {
  action: (s: FormState, f: FormData) => Promise<FormState>;
  submitLabel: string;
  messages: { duplicate: string; invalid: string; generic: string; inMyCourses?: string };
  children: React.ReactNode;
}) {
  const [state, formAction, pending] = useActionState(action, {});
  return (
    <form action={formAction} className="grid gap-4 sm:grid-cols-2">
      {children}
      <div className="flex flex-wrap items-center gap-3 sm:col-span-2">
        <button disabled={pending} className="btn btn-primary">
          {submitLabel}
        </button>
        {state.error ? (
          <p role="alert" className="text-sm text-danger">
            {messages[state.error] ?? messages.generic}
          </p>
        ) : null}
      </div>
    </form>
  );
}
