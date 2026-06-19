import { API_BASE } from '../../utils/config'

const TOP_TABS = ['头条', '最新', 'AI', '科技', '商业']

Page({

  data: {
    activeTab: '最新',
    topTabs: TOP_TABS,
    news: [],
    hotTopics: [],
    loading: true,
    drawerOpen: false,
    menuItems: [
      { id: 'topic-subscriptions', icon: '🔔', label: '话题订阅' },
      { id: 'company-watchlist', icon: '🏢', label: '公司关注' },
      { id: 'keyword-alerts', icon: '🔍', label: '关键词提醒' },
      { id: 'divider-1', icon: '', label: '', divider: true },
      { id: 'general-feedback', icon: '💬', label: '用户反馈' },
      { id: 'contact', icon: '📧', label: '联系方式' },
      { id: 'about', icon: 'ℹ️', label: '关于我们' },
      { id: 'divider-2', icon: '', label: '', divider: true },
      { id: 'settings', icon: '⚙️', label: '设置' }
    ]
  },

  onLoad() {
    this.fetchContent()
  },

  onShow() {
    const tabBar = this.getTabBar()
    if (tabBar) {
      tabBar.setData({ selected: 0 })
    }
  },

  onPullDownRefresh() {
    this.fetchContent()
  },

  fetchContent() {
    const tab = this.data.activeTab
    if (tab === '头条') {
      this.fetchHot()
    } else {
      const category = tab === '最新' ? undefined : this.getCategory(tab)
      this.fetchNews(category)
    }
  },

  getCategory(tab: string): string | undefined {
    const map: Record<string, string> = {
      'AI': '人工智能',
      '科技': '芯片半导体,航天太空,手机数码,云计算,先进制造,量子计算,能源工程,开发工具/开源,网络安全',
      '商业': '创业融资,金融科技,政策监管'
    }
    return map[tab]
  },

  fetchNews(category?: string) {
    this.setData({ loading: true })
    let url = `${API_BASE}/news?page=1&page_size=50`
    if (category) {
      url += `&category=${encodeURIComponent(category)}`
    }

    wx.request({
      url,
      success: (res: any) => {
        const list = res.data?.data || []
        this.setData({ news: list, loading: false })
        wx.stopPullDownRefresh()
      },
      fail: () => {
        this.setData({ loading: false })
        wx.stopPullDownRefresh()
      }
    })
  },

  fetchHot() {
    this.setData({ loading: true })
    wx.request({
      url: `${API_BASE}/hot?limit=10`,
      success: (res: any) => {
        this.setData({ hotTopics: res.data || [], loading: false })
        wx.stopPullDownRefresh()
      },
      fail: () => {
        this.setData({ loading: false })
        wx.stopPullDownRefresh()
      }
    })
  },

  switchTab(e: any) {
    const tab = e.currentTarget.dataset.tab
    if (tab === this.data.activeTab) return
    this.setData({ activeTab: tab, loading: true, news: [], hotTopics: [] })
    this.fetchContent()
  },

  goDetail(e: any) {
    const id = e.currentTarget.dataset.id
    if (!id) return
    wx.navigateTo({ url: `/pages/detail/detail?id=${id}` })
  },

  toggleDrawer() {
    this.setData({ drawerOpen: !this.data.drawerOpen })
  },

  closeDrawer() {
    this.setData({ drawerOpen: false })
  },

  onMenuTap(e: any) {
    const id = e.currentTarget.dataset.id
    this.closeDrawer()
    if (id === 'settings') {
      wx.switchTab({ url: '/pages/mine/mine' })
    } else if (id === 'general-feedback') {
      wx.navigateTo({ url: '/pages/feedback/feedback' })
    }
  }
})
