// Bundles the server into one CommonJS file, which is the format Reddit's runtime needs.
import esbuild from "esbuild";
await esbuild.build({
  bundle: true, logLevel: "info", entryPoints: ["src/server/index.js"], outfile: "dist/server/index.cjs",
  format: "cjs", platform: "node", target: "node22",
});
