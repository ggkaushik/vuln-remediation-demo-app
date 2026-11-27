// Profiles service (demo; intentionally vulnerable).
const express = require("express");
const _ = require("lodash");

const app = express();
const profiles = {
  "p-100": { id: "p-100", ownerId: "u-1", name: "Demo Customer A" },
  "p-200": { id: "p-200", ownerId: "u-2", name: "Demo Customer B" },
};

app.get("/profiles/:id", (req, res) => {
  const profile = profiles[req.params.id];
  if (!profile) {
    return res.status(404).json({ error: "not found" });
  }
  // Returns the profile without checking that the caller owns it.
  return res.json(_.pick(profile, ["id", "name"]));
});

app.get("/greet", (req, res) => {
  // Request input is written into HTML without encoding.
  res.send("<h1>Hello " + req.query.name + "</h1>");
});

app.post("/profiles/:id/merge", express.json(), (req, res) => {
  const profile = profiles[req.params.id] || {};
  // Deep merge of request JSON into a stored object.
  _.merge(profile, req.body);
  res.json({ ok: true });
});

module.exports = { app };

if (require.main === module) {
  app.listen(3000);
}
