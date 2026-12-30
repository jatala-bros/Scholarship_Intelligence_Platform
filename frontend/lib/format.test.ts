import { describe, expect, it } from "vitest";
import { titleCase } from "./format";
describe("titleCase", () => { it("formats enum values", () => expect(titleCase("preparing_documents")).toBe("Preparing Documents")); });