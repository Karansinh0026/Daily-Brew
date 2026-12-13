import { useEffect, useState } from 'react'
import { fetchContent } from '../lib/content'

// Files already loaded in this visit, so going back to a page doesn't fetch it again.
const cache = new Map()

/** Load one content JSON file. Returns { data, error, loading }. */
export function useContent(path) {
  const [state, setState] = useState({ path: null, data: null, error: null })

  useEffect(() => {
    if (cache.has(path)) {
      setState({ path, data: cache.get(path), error: null })
      return
    }
    const controller = new AbortController()
    fetchContent(path, controller.signal)
      .then((data) => {
        cache.set(path, data)
        setState({ path, data, error: null })
      })
      .catch((error) => {
        if (error.name !== 'AbortError') setState({ path, data: null, error })
      })
    return () => controller.abort() // page changed before the file arrived
  }, [path])

  // Until the effect runs for a new path, don't show the previous path's data.
  const current = state.path === path ? state : { data: cache.get(path) ?? null, error: null }
  return { data: current.data, error: current.error, loading: !current.data && !current.error }
}
