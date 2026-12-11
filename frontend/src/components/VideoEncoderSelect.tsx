import { useEffect, useState } from "react";
import { ApiClient } from "../api/client";
import type { VideoEncodersResponse } from "../types";

interface Props {
  api: ApiClient;
  target: "uvc" | "multiview";
  cameraId?: string;
  width?: number;
  height?: number;
  label: string;
  value: string;
  onChange: (encoder: string) => void;
}

const kindLabels = { cpu: "CPU", gpu: "GPU", hardware: "Hardware" };

export function VideoEncoderSelect({ api, target, cameraId, width, height, label, value, onChange }: Props): JSX.Element {
  const [result, setResult] = useState<VideoEncodersResponse | null>(null);
  const [error, setError] = useState("");
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    let current = true;
    setResult(null);
    setError("");
    const timer = window.setTimeout(() => {
      void api.getVideoEncoders(target, { cameraId, width, height, refresh: refresh > 0 })
        .then(response => { if (current) setResult(response); })
        .catch(() => { if (current) setError("Could not check the encoders. Refresh to retry."); });
    }, 250);
    return () => { current = false; window.clearTimeout(timer); };
  }, [api, target, cameraId, width, height, refresh]);

  const items = result?.items ?? [];
  const missing = value !== "auto" && !items.some(item => item.name === value);
  const active = Object.entries(result?.active ?? {});
  return (
    <div className="encoder-setting">
      <label>
        {label}
        <select value={value} onChange={event => onChange(event.target.value)}>
          <option value="auto">Auto</option>
          {missing && <option value={value}>{value}{result ? " (unavailable)" : ""}</option>}
          {items.map(item => <option key={item.name} value={item.name}>{item.name} ({kindLabels[item.kind]})</option>)}
        </select>
      </label>
      {!result && !error && <small className="field-help" role="status">Checking FFmpeg encoders…</small>}
      {error && <small className="field-help" role="status">{error}</small>}
      {result && items.length === 0 && <small className="field-help">No H.264 encoder passed the test.</small>}
      {active.map(([path, encoder]) => (
        <small key={path} className="field-help">
          {target === "multiview" ? `${path} uses ${encoder}` : `Active encoder: ${encoder}`}
        </small>
      ))}
      <button type="button" aria-label={`Refresh ${label.toLowerCase()} options`}
        disabled={!result && !error} onClick={() => setRefresh(previous => previous + 1)}>
        Refresh encoders
      </button>
    </div>
  );
}
