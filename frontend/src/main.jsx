import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App.jsx";

// Fonts are bundled locally via npm - critical, because RIPPLE runs on
// an internet-free network where CDN fonts would never load.
import "@fontsource/sora/600.css";
import "@fontsource/sora/700.css";

import "./styles/global.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
