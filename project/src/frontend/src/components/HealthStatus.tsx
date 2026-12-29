"use client";

import { useTranslations } from "next-intl";
import { useEffect, useState } from "react";
import { api } from "@/lib/api/client";
import type { components } from "@/lib/api/schema";

type Health = components["schemas"]["Health"];
type State =
  | { kind: "loading" }
  | { kind: "backendDown" }
  | { kind: "ok"; health: Health };

const REFRESH_MS = 5000;

export function HealthStatus() {
  const t = useTranslations("Status");
  const [state, setState] = useState<State>({ kind: "loading" });

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const { data } = await api.GET("/api/health");
        if (active)
          setState(
            data ? { kind: "ok", health: data } : { kind: "backendDown" },
          );
      } catch {
        if (active) setState({ kind: "backendDown" });
      }
    }
    load();
    const timer = setInterval(load, REFRESH_MS);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  if (state.kind === "loading") return <p>{t("loading")}</p>;
  if (state.kind === "backendDown") {
    return (
      <p
        role="alert"
        className="rounded border border-red-500 p-3 text-red-600"
      >
        {t("backendDown")}
      </p>
    );
  }

  const { database, ocr, storage, llm } = state.health;
  return (
    <section aria-labelledby="status-heading">
      <h2 id="status-heading" className="mb-2 text-lg font-medium">
        {t("heading")}
      </h2>
      <dl className="grid grid-cols-[auto_1fr] gap-x-6 gap-y-1">
        <dt>{t("database")}</dt>
        <dd className={database === "up" ? "text-green-600" : "text-red-600"}>
          {t(database)}
        </dd>
        <dt>{t("ocr")}</dt>
        <dd className={ocr === "up" ? "text-green-600" : "text-red-600"}>
          {t(ocr)}
        </dd>
        <dt>{t("storage")}</dt>
        <dd className={storage === "up" ? "text-green-600" : "text-red-600"}>
          {t(storage)}
        </dd>
        <dt>{t("llm")}</dt>
        <dd>
          {llm.provider} ({llm.model})
        </dd>
      </dl>
    </section>
  );
}
