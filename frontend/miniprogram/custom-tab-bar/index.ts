Component({
  data: {
    selected: 0,
    list: [
      { pagePath: '/pages/index/index', text: '首页', icon: '🏠' },
      { pagePath: '/pages/search/search', text: '搜索', icon: '🔍' },
      { pagePath: '/pages/favorites/favorites', text: '收藏', icon: '⭐' },
      { pagePath: '/pages/mine/mine', text: '我的', icon: '👤' }
    ]
  },
  methods: {
    switchTab(e: any) {
      const index = e.currentTarget.dataset.index
      const path = e.currentTarget.dataset.path
      if (this.data.selected === index) return
      wx.switchTab({ url: path })
    }
  }
})
