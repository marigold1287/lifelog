import Kakeibo from "./components/Kakeibo.vue"
import KakeiboSearch from "./components/KakeiboSearch.vue"


export const BASE_URL = "/asset/kakeibo"

export default [
  { path: BASE_URL, component: Kakeibo },
  { path: `${BASE_URL}/search`, component: KakeiboSearch },
]