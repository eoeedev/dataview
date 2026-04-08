/**
 * AG Grid Enterprise 초기화 모듈.
 * 라이선스 키를 환경 변수에서 읽어 적용한다.
 * 키가 없으면 워터마크가 표시되지만 개발/테스트는 정상 동작한다.
 */
import { LicenseManager } from 'ag-grid-enterprise'

export function initAgGridLicense() {
  const key = import.meta.env.VITE_AG_GRID_LICENSE_KEY
  if (key) {
    LicenseManager.setLicenseKey(key)
  }
  // 키가 없으면 콘솔 경고만 발생 (개발 환경에서는 정상 동작)
}

/** AG Grid 공통 기본 설정 */
export const defaultGridOptions = {
  animateRows: false,           // 과한 애니메이션 금지
  pagination: true,
  paginationPageSize: 50,
  paginationPageSizeSelector: [20, 50, 100, 500],
  enableRangeSelection: true,
  enableCharts: false,
  rowGroupPanelShow: 'always' as const,
  pivotPanelShow: 'always' as const,
  sideBar: {
    toolPanels: [
      {
        id: 'columns',
        labelDefault: 'Columns',
        labelKey: 'columns',
        iconKey: 'columns',
        toolPanel: 'agColumnsToolPanel',
      },
      {
        id: 'filters',
        labelDefault: 'Filters',
        labelKey: 'filters',
        iconKey: 'filter',
        toolPanel: 'agFiltersToolPanel',
      },
    ],
    defaultToolPanel: '',
  },
}
