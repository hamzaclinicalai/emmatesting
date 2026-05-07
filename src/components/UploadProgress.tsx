interface Props {
  progress: number; // 0-1
}

export function UploadProgress({ progress }: Props) {
  const pct = Math.round(progress * 100);
  return (
    <div className="upload-progress">
      <div className="upload-progress-label">Uploading video... {pct}%</div>
      <div className="progress-bar-track">
        <div className="progress-bar-fill" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
