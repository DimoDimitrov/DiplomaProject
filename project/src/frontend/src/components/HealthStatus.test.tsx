import { cleanup, render, screen } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, expect, test, vi } from "vitest";
import messages from "../../messages/en.json";
import { api } from "@/lib/api/client";
import { HealthStatus } from "./HealthStatus";

vi.mock("@/lib/api/client", () => ({ api: { GET: vi.fn() } }));
const get = vi.mocked(api.GET);

afterEach(() => {
  cleanup();
  vi.resetAllMocks();
});

function renderStatus() {
  render(
    <NextIntlClientProvider locale="en" messages={messages}>
      <HealthStatus />
    </NextIntlClientProvider>,
  );
}

test("shows each service state", async () => {
  get.mockResolvedValue({
    data: {
      database: "up",
      ocr: "down",
      llm: { provider: "fake", model: "gemini-helium" },
    },
    response: new Response(),
  } as Awaited<ReturnType<typeof api.GET>>);
  renderStatus();

  expect(await screen.findByText("Database")).toBeTruthy();
  expect(screen.getByText("Database").nextElementSibling?.textContent).toBe(
    "up",
  );
  expect(
    screen.getByText("Text recognition (OCR)").nextElementSibling?.textContent,
  ).toBe("down");
  expect(screen.getByText("fake (gemini-helium)")).toBeTruthy();
});

test("says so when the backend is down", async () => {
  get.mockRejectedValue(new TypeError("fetch failed"));
  renderStatus();

  expect((await screen.findByRole("alert")).textContent).toBe(
    messages.Status.backendDown,
  );
});

test("treats an error response as backend down", async () => {
  get.mockResolvedValue({
    error: "Internal Server Error",
    response: new Response(null, { status: 500 }),
  } as Awaited<ReturnType<typeof api.GET>>);
  renderStatus();

  expect(await screen.findByRole("alert")).toBeTruthy();
});
