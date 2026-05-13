import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App';
import { AuthProvider } from './context/AuthContext';
import { RoomContext } from './context/RoomContext';
import { SearchDatesProvider } from './context/SearchDatesContext';
import './style/fonts.css';
import './style/index.css';

const rootEl = document.getElementById('root');
if (!rootEl) throw new Error('Root element not found');

createRoot(rootEl).render(
  <AuthProvider>
    <RoomContext>
      <SearchDatesProvider>
        <StrictMode>
          <App />
        </StrictMode>
      </SearchDatesProvider>
    </RoomContext>
  </AuthProvider>,
);
