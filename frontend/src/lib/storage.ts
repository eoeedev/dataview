/**
 * localStorage 기반 그리드 상태 저장/복원 유틸리티.
 * 탭 키별로 상태를 저장해 탭 전환 후에도 상태를 유지한다.
 */

const PREFIX = 'grid_state_'

export function saveGridState(tabKey: string, state: unknown) {
  try {
    localStorage.setItem(PREFIX + tabKey, JSON.stringify(state))
  } catch {
    // localStorage 용량 초과 등의 오류는 무시
  }
}

export function loadGridState(tabKey: string): unknown | null {
  try {
    const raw = localStorage.getItem(PREFIX + tabKey)
    return raw ? JSON.parse(raw) : null
  } catch {
    return null
  }
}

export function clearGridState(tabKey: string) {
  localStorage.removeItem(PREFIX + tabKey)
}
