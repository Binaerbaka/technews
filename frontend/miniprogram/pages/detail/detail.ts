import { API_BASE } from '../../utils/config'

Page({

  data: {
    news: {} as any,
    keywords: [] as string[],
    isFavorited: false
  },

  onLoad(options: any) {
    const id = options.id
    this.fetchDetail(id)
  },

  fetchDetail(id: number) {
    wx.request({
      url: `${API_BASE}/news/${id}`,
      success: (res: any) => {
        const news = res.data
        const kw = news.keywords || ''
        this.setData({
          news,
          keywords: kw ? kw.split('，').filter((k: string) => k.trim()) : []
        })
        this.checkFavorite(news.id)
      }
    })
  },

  checkFavorite(id: number) {
    const favs = wx.getStorageSync('favorites') || []
    const found = favs.some((item: any) => item.id === id)
    this.setData({ isFavorited: found })
  },

  toggleFavorite() {
    const news = this.data.news
    if (!news.id) return

    let favs = wx.getStorageSync('favorites') || []
    const index = favs.findIndex((item: any) => item.id === news.id)

    if (index > -1) {
      favs.splice(index, 1)
      wx.showToast({ title: '已取消收藏', icon: 'none' })
    } else {
      favs.push({
        id: news.id,
        title_cn: news.title_cn || news.title_en,
        summary_cn: news.summary_cn || '',
        source: news.source,
        category: news.category,
        published_at: news.published_at
      })
      wx.showToast({ title: '已收藏', icon: 'success' })
    }

    wx.setStorageSync('favorites', favs)
    this.setData({ isFavorited: index === -1 })
  },

  openSource() {
    if (!this.data.news.url) return
    wx.setClipboardData({
      data: this.data.news.url
    })
  }
})
