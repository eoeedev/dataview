import { createBrowserRouter } from 'react-router-dom'
import { AppShell } from '@/layout/AppShell'
import { DashboardPage } from '@/pages/DashboardPage'
import { ConnectionsPage } from '@/pages/ConnectionsPage'
import { DataCatalogPage } from '@/pages/DataCatalogPage'
import { BatchCatalogPage } from '@/pages/BatchCatalogPage'
import { LogsPage } from '@/pages/LogsPage'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <AppShell />,
    children: [
      { index: true, element: <DashboardPage /> },
      { path: 'connections', element: <ConnectionsPage /> },
      { path: 'data-catalog', element: <DataCatalogPage /> },
      { path: 'batch-jobs', element: <BatchCatalogPage /> },
      { path: 'logs', element: <LogsPage /> },
    ],
  },
])
