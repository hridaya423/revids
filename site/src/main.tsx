import '@fontsource-variable/geist';
import '@fontsource-variable/geist-mono';
import '@/components/glaze/styles.css';
import './site.css';
import {StrictMode} from 'react';
import {createRoot} from 'react-dom/client';
import {GlazePortalProvider} from '@/lib/glaze/portal';
import {App} from './components/App';

createRoot(document.getElementById('root')!).render(
  <StrictMode><GlazePortalProvider><App/></GlazePortalProvider></StrictMode>,
);
