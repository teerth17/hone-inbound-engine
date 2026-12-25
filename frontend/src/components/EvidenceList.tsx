import type { Citation } from '../types'

export default function EvidenceList({ evidence }: { evidence: Citation[] | string[] }) {
  return (
    <ul>
      {evidence.map((e, idx) =>
        typeof e === 'string' ? (
          <li key={idx}>{e}</li>
        ) : (
          <li key={idx}>
            <strong>{e.source}:</strong> {e.claim}
            {e.supports_conclusion ? '' : ' — does not support the conclusion'}
          </li>
        ),
      )}
    </ul>
  )
}
