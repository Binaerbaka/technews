import { API_BASE } from '../../utils/config'

const CATEGORIES = [
  '人工智能', '芯片半导体', '电动汽车', '航天太空',
  '社交媒体', '网络安全', '手机数码', '云计算',
  '创业融资', '政策监管', 'Web3加密', '生物科技',
  '绿色科技', '金融科技', '农业科技', '先进制造',
  '量子计算', '能源工程', '开发工具/开源', '其他科技'
]

const SOURCES = [
  'Ars Technica', 'TechCrunch', 'The Verge', 'Wired'
]

const REGIONS = [
  '硅谷', '国内', '欧洲', '亚洲', '全球'
]

Page({

  data: {
    keyword: '',
    activeChip: '',
    chipType: '',
    results: [] as any[],
    allNews: [] as any[],
    searched: false,
    loading: true,
    sections: {
      categories: CATEGORIES,
      sources: SOURCES,
      regions: REGIONS
    }
  },

  onShow() {
    const tabBar = this.getTabBar()
    if (tabBar) {
      tabBar.setData({ selected: 1 })
    }
    this.fetchAllNews()
  },

  fetchAllNews() {
    this.setData({ loading: true })
    wx.request({
      url: `${API_BASE}/news?page=1&page_size=200`,
      success: (res: any) => {
        const list = res.data?.data || []
        this.setData({ allNews: list, loading: false })
        if (this.data.activeChip) {
          this.applyFilter()
        }
      },
      fail: () => {
        this.setData({ loading: false })
      }
    })
  },

  onInput(e: any) {
    const keyword = e.detail.value
    this.setData({ keyword, activeChip: '', chipType: '' })
    if (!keyword.trim()) {
      this.setData({ results: [], searched: false })
      return
    }
    this.doTextSearch(keyword.trim())
  },

  onClear() {
    this.setData({
      keyword: '',
      activeChip: '',
      chipType: '',
      results: [],
      searched: false
    })
  },

  onChipTap(e: any) {
    const label = e.currentTarget.dataset.label
    const type = e.currentTarget.dataset.type

    if (this.data.activeChip === label) {
      this.onClear()
      return
    }

    this.setData({
      activeChip: label,
      chipType: type,
      keyword: '',
      results: [],
      searched: false
    })

    if (this.data.allNews.length > 0) {
      this.applyFilter()
    } else {
      this.setData({ loading: true })
    }
  },

  applyFilter() {
    const label = this.data.activeChip
    const type = this.data.chipType
    const allNews = this.data.allNews

    let results: any[]

    if (type === 'category') {
      results = allNews.filter((item: any) =>
        (item.category || '') === label
      )
    } else if (type === 'source') {
      results = allNews.filter((item: any) =>
        (item.source || '') === label
      )
    } else if (type === 'region') {
      results = allNews.filter((item: any) =>
        (item.region || '') === label
      )
    } else {
      results = []
    }

    this.setData({ results, searched: true, loading: false })
  },

  doTextSearch(keyword: string) {
    const lower = keyword.toLowerCase()
    const results = this.data.allNews.filter((item: any) => {
      const title = (item.title_cn || '').toLowerCase()
      const summary = (item.summary_cn || '').toLowerCase()
      const category = (item.category || '').toLowerCase()
      const source = (item.source || '').toLowerCase()
      return title.includes(lower) ||
        summary.includes(lower) ||
        category.includes(lower) ||
        source.includes(lower)
    })
    this.setData({ results, searched: true })
  },

  goDetail(e: any) {
    const id = e.currentTarget.dataset.id
    if (!id) return
    wx.navigateTo({ url: `/pages/detail/detail?id=${id}` })
  }
})
