const test = require("node:test");
const assert = require("node:assert");
const { app } = require("../src/server");

test("app exports an express application", () => {
  assert.strictEqual(typeof app.get, "function");
});
