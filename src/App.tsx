import { useState, useEffect } from "react";
import { open } from "@tauri-apps/plugin-dialog";
import { convertFileSrc } from "@tauri-apps/api/core";
import { Wifi, WifiOff, Loader } from "lucide-react";
import { checkHealth } from "./api";
import { PipelineAnalysis } from "./components/PipelineAnalysis";
import { Library } from "./components/Library";
import { getActiveFieldOfUse, getDefaultProcedure } from "./fieldOfUse";
import logoNav from "./assets/logo-emma.png";
import "./App.css";

type Tab = "live" | "library";

const fou = getActiveFieldOfUse();

function App() {
  const [tab, setTab] = useState<Tab>("live");
  const [procedure, setProcedure] = useState<string>(getDefaultProcedure(fou) ?? "");
  const [videoSrc, setVideoSrc] = useState<string | null>(null);
  const [backendStatus, setBackendStatus] = useState<"checking" | "connected" | "disconnected">("checking");

  // Check backend health on mount
  useEffect(() => {
    checkHealth()
      .then((ok) => setBackendStatus(ok ? "connected" : "disconnected"))
      .catch(() => setBackendStatus("disconnected"));
  }, []);

  async function selectVideo(): Promise<string | null> {
    const selected = await open({
      multiple: false,
      filters: [
        { name: "Video Files", extensions: ["mp4", "mov", "avi", "mkv", "webm"] },
      ],
    });

    if (selected) {
      const path = selected as string;
      setVideoSrc(convertFileSrc(path));
      return path;
    }
    return null;
  }

  const showDropdown = fou.procedures.length > 1;

  return (
    <main className="app">
      <header className="header">
        <div className="header-left">
          <img src={logoNav} alt="EMMA" className="header-logo" />
          {showDropdown && (
            <select
              className="procedure-select"
              value={procedure}
              onChange={(e) => setProcedure(e.target.value)}
            >
              {fou.procedures.map((p, i) => (
                <option key={i} value={p.value ?? ""} disabled={p.value === null}>
                  {p.label}{p.value === null ? " (coming soon)" : ""}
                </option>
              ))}
            </select>
          )}
        </div>

        <nav className="header-tabs">
          <button
            className={`header-tab${tab === "live" ? " header-tab-active" : ""}`}
            onClick={() => setTab("live")}
          >
            Video Analysis
          </button>
          <button
            className={`header-tab${tab === "library" ? " header-tab-active" : ""}`}
            onClick={() => setTab("library")}
          >
            Library
          </button>
        </nav>

        <div className="header-controls">
          <span className={`backend-status ${backendStatus}`}>
            {backendStatus === "connected" ? (
              <><Wifi size={12} />Connected</>
            ) : backendStatus === "checking" ? (
              <><Loader size={12} />Checking...</>
            ) : (
              <><WifiOff size={12} />Offline</>
            )}
          </span>
        </div>
      </header>

      {tab === "live" ? (
        <PipelineAnalysis
          videoSrc={videoSrc}
          procedure={procedure}
          procedures={fou.procedures}
          onProcedureChange={setProcedure}
          backendStatus={backendStatus}
          onSelectVideo={selectVideo}
        />
      ) : (
        <Library />
      )}
    </main>
  );
}

export default App;
