import type { ReactNode } from 'react'

const paths = [
  'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  'M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5',
  'M3 13l3-9h12l3 9v7H3z M3 13h5l2 3h4l2-3h5',
  'M2 12h5l3-9 4 18 3-9h5',
  'M12 3L2 21h20z M12 9v5 M12 17v.5',
  'M12 2l9 4v6q-1 7-9 10-8-3-9-10V6z M8 12l3 3 5-6',
  'M3 10a9 9 0 1 1 2 8 M3 4v6h6 M12 7v5l3 2',
  'M4 12l5 5L20 6',
  'M12 3a9 9 0 1 1-.01 0 M12 7v5l3 2',
  'M3 3l18 8-18 10 3-10z M6 11h15',
]
export function Icon({ n }: { n: number }) {
  return <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none"
    stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <path d={paths[n]} />
  </svg>
}

const states: Record<string, string> = {
  routed: 'Qualified', approval: 'Pending approval', escalated: 'Escalated',
  rejected: 'Rejected', delivered: 'CRM delivered', failure: 'CRM failed',
  timeout: 'CRM timeout', none: 'No delivery',
}
export function Badge({ state }: { state: string }) {
  return <span className={'badge ' + state}>{states[state] ?? state}</span>
}
export function Heading({ title, children }: { title: string, children?: ReactNode }) {
  return <div className="line"><h2>{title}</h2>{children}</div>
}
