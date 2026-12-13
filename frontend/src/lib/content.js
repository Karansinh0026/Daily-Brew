// Load page content (products, offer, credits) from the JSON files in public/content.
// They are fetched at run time, so editing a JSON file changes the page with no code change.

/** Fetch /content/<path>. Throws if the file is missing or isn't JSON. */
export async function fetchContent(path, signal) {
  const res = await fetch(`/content/${path}`, { signal })
  // Flask and the Vite dev server both answer unknown paths with index.html (status 200),
  // so a missing file is detected by its content type, not only the status.
  const type = res.headers.get('content-type') || ''
  if (!res.ok || !type.includes('json')) throw new Error(`Content not found: ${path}`)
  return res.json()
}
