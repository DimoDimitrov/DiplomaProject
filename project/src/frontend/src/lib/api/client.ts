import createClient from "openapi-fetch";
import type { paths } from "./schema";

// Same origin: Next.js forwards /api/* to the backend (see next.config.ts).
export const api = createClient<paths>({ baseUrl: "" });
