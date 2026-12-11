import { Suspense, lazy, useState } from 'react'
import { Landing } from './pages/Landing'
import { Onboarding } from './components/Onboarding'
import { usePathname } from './lib/router'
import { hasOnboarded } from './lib/settings'

const Preprocess = lazy(() => import('./pages/Preprocess').then((mod) => ({ default: mod.Preprocess })))
const HowItWorks = lazy(() => import('./pages/HowItWorks').then((mod) => ({ default: mod.HowItWorks })))
const Tests = lazy(() => import('./pages/Tests').then((mod) => ({ default: mod.Tests })))
const Developer = lazy(() => import('./pages/Developer').then((mod) => ({ default: mod.Developer })))
const Design = lazy(() => import('./pages/Design').then((mod) => ({ default: mod.Design })))

function App() {
  const pathname = usePathname()
  // Read once on mount: flipping this mid-session would re-open the overlay.
  const [showOnboarding, setShowOnboarding] = useState(() => !hasOnboarded())

  const page = (() => {
    if (pathname === '/preprocess' || pathname === '/upload') return <Preprocess />
    if (pathname === '/how-it-works') return <HowItWorks />
    if (pathname === '/tests') return <Tests />
    if (pathname === '/design') return <Design />
    if (pathname === '/developer') return <Developer />
    return <Landing />
  })()

  return (
    <>
      <Suspense fallback={null}>{page}</Suspense>
      {showOnboarding && <Onboarding onDone={() => setShowOnboarding(false)} />}
    </>
  )
}

export default App
