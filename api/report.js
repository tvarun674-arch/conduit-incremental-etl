const rows = require("../report.json");
module.exports = (req, res) => {
  const value = req.query["source"];
  if (value !== undefined && typeof value !== "string")
    return res.status(400).json({ error: "Expected a single value" });
  res.setHeader("Cache-Control", "public, s-maxage=300");
  res
    .status(200)
    .json(
      value === undefined
        ? rows
        : rows.filter((row) => String(row.source) === value),
    );
};
