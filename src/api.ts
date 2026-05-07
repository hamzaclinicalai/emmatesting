export const API_URL = "http://localhost:8080";

export async function checkHealth(): Promise<boolean> {
  try {
    const resp = await fetch(`${API_URL}/health`);
    const data = await resp.json();
    return data.status === "ok";
  } catch {
    return false;
  }
}

export function getSSEUrl(jobId: string): string {
  return `${API_URL}/analyze/${jobId}/stream`;
}

interface GcsCacheEntry {
  gcs_uri: string;
  duration: number;
  filename: string;
}

/**
 * Check the GCS cache for a pre-uploaded video.
 * Returns the cached entry if found, null otherwise.
 */
async function lookupGcsCache(filePath: string): Promise<GcsCacheEntry | null> {
  try {
    const resp = await fetch(`${API_URL}/gcs-cache`);
    if (!resp.ok) return null;
    const cache: Record<string, GcsCacheEntry> = await resp.json();
    return cache[filePath] ?? null;
  } catch {
    return null;
  }
}

/**
 * Upload a local video file to the analysis endpoint.
 *
 * If the file was pre-uploaded to GCS (via scripts/upload-to-gcs.py),
 * sends the gs:// URI directly — skipping the upload entirely.
 * Otherwise falls back to full blob upload with progress tracking.
 */
export function uploadLocalVideo(
  filePath: string,
  procedure: string,
  onProgress?: (fraction: number) => void,
): Promise<{ job_id: string; status: string }> {
  return new Promise(async (resolve, reject) => {
    try {
      // Check GCS cache first — skip upload if video is already staged
      const cached = await lookupGcsCache(filePath);
      if (cached) {
        console.log(`GCS cache hit: ${cached.gcs_uri} (${cached.duration}s)`);
        onProgress?.(1);

        const formData = new FormData();
        formData.append("procedure", procedure);
        formData.append("gcs_uri", cached.gcs_uri);
        formData.append("duration", String(cached.duration));

        const resp = await fetch(`${API_URL}/analyze`, {
          method: "POST",
          body: formData,
        });
        if (resp.ok) {
          resolve(await resp.json());
        } else {
          reject(new Error(`Analyze failed: ${resp.status} ${resp.statusText}`));
        }
        return;
      }

      // Local path mode — send file path to backend, it reads from disk directly
      const formData = new FormData();
      formData.append("local_path", filePath);
      formData.append("procedure", procedure);

      onProgress?.(1); // Instant — no transfer needed

      const resp = await fetch(`${API_URL}/analyze`, {
        method: "POST",
        body: formData,
      });

      if (resp.ok) {
        resolve(await resp.json());
      } else {
        reject(new Error(`Analyze failed: ${resp.status} ${resp.statusText}`));
      }
    } catch (err) {
      reject(err);
    }
  });
}
