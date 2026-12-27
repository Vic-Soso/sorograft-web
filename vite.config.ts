import { defineConfig } from "vite";

// The app is static: index.html, a bundle, and the sorograft engine
// (web/public/sorograft.wasm, built by `npm run engine`). `base: "./"` lets
// the same build work on GitHub Pages under /sorograft-web/ and locally.
export default defineConfig({
  root: "web",
  base: "./",
  build: { outDir: "../dist", emptyOutDir: true },
});
