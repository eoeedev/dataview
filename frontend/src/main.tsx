import React from 'react'
import ReactDOM from 'react-dom/client'
import { Providers } from './app/providers'
import { initAgGridLicense } from './lib/aggrid'
import './styles/index.css'

// AG Grid Enterprise 라이선스 초기화
initAgGridLicense()

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <Providers />
  </React.StrictMode>
)
