import { expect, test } from "vitest";
import bg from "../../messages/bg.json";
import en from "../../messages/en.json";

function keys(messages: object, prefix = ""): string[] {
  return Object.entries(messages).flatMap(([key, value]) =>
    typeof value === "object"
      ? keys(value, `${prefix}${key}.`)
      : [`${prefix}${key}`],
  );
}

test("bg and en have the same keys", () => {
  expect(keys(bg).sort()).toEqual(keys(en).sort());
});
