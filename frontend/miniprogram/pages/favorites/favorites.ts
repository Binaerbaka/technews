Page({

  data: {
    favorites: [] as any[],
    empty: true
  },

  onShow() {
    const tabBar = this.getTabBar()
    if (tabBar) {
      tabBar.setData({ selected: 2 })
    }
    this.loadFavorites()
  },

  loadFavorites() {
    const favs = wx.getStorageSync('favorites') || []
    this.setData({
      favorites: favs,
      empty: favs.length === 0
    })
  },

  removeFavorite(e: any) {
    const id = e.currentTarget.dataset.id
    let favs = wx.getStorageSync('favorites') || []
    favs = favs.filter((item: any) => item.id !== id)
    wx.setStorageSync('favorites', favs)
    this.loadFavorites()
  },

  goDetail(e: any) {
    const id = e.currentTarget.dataset.id
    if (!id) return
    wx.navigateTo({ url: `/pages/detail/detail?id=${id}` })
  }
})
