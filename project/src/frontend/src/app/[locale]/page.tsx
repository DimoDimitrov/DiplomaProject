import { useTranslations } from "next-intl";
import { setRequestLocale } from "next-intl/server";
import { use } from "react";
import { HealthStatus } from "@/components/HealthStatus";
import { LanguageSwitch } from "@/components/LanguageSwitch";

export default function HomePage({ params }: PageProps<"/[locale]">) {
  const { locale } = use(params);
  setRequestLocale(locale);
  const t = useTranslations("HomePage");

  return (
    <main className="mx-auto flex max-w-xl flex-col gap-6 p-8">
      <header className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">{t("title")}</h1>
        <LanguageSwitch />
      </header>
      <p>{t("subtitle")}</p>
      <HealthStatus />
    </main>
  );
}
