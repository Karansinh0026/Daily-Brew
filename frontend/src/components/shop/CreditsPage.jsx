import { useContent } from '../../hooks/useContent'

/** Photo credits (CC BY / CC BY-SA require naming the author, licence and changes). */
export function CreditsPage() {
  const { data, error } = useContent('credits.json')

  return (
    <section className="section credits">
      <h1>Photo credits</h1>
      {error && <p className="notice">The credits list couldn't load.</p>}
      {data && <p>{data.note}</p>}
      <ul className="credits__list">
        {data?.photos.map((p) => (
          <li key={p.image} className="credit">
            <img src={p.image} alt="" loading="lazy" />
            <div>
              <p><a href={p.source} target="_blank" rel="noreferrer">{p.title}</a></p>
              <p>By {p.author || 'unknown author'} ·{' '}
                {p.licenseUrl ? <a href={p.licenseUrl} target="_blank" rel="noreferrer">{p.license}</a> : p.license}
              </p>
              <p className="credit__changes">{p.changes}</p>
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}

export function NotFoundPage() {
  return (
    <section className="section page-message">
      <h1>This page doesn't exist.</h1>
      <a href="#/" className="btn">Go to the home page</a>
    </section>
  )
}
