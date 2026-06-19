import { API_BASE } from '../../utils/config'

const defaultAvatar = ''

Page({

  data: {
    avatarUrl: '',
    nickname: '',

    totalArticles: 0,
    favoriteCount: 0,
    apiStatus: '',

    fontSize: 0,
    fontSizes: ['小', '中', '大'],

    difficulty: '',
    difficultyLabels: ['入门', '进阶', '专家'],

    imageFree: false,
    breakingPush: false,
    dailyDigest: false,
    topicAlert: false,
  },

  onShow() {
    const tabBar = this.getTabBar()
    if (tabBar) {
      tabBar.setData({ selected: 3 })
    }
    this.loadUserInfo()
    this.loadSettings()
    this.loadStats()
  },

  loadUserInfo() {
    const avatarUrl = wx.getStorageSync('userAvatar') || defaultAvatar
    const nickname = wx.getStorageSync('userNickname') || ''
    this.setData({ avatarUrl, nickname })
  },

  onChooseAvatar(e: any) {
    const { avatarUrl } = e.detail
    this.setData({ avatarUrl })
    wx.setStorageSync('userAvatar', avatarUrl)
  },

  onNicknameInput(e: any) {
    this.setData({ nickname: e.detail.value })
  },

  onNicknameBlur(e: any) {
    wx.setStorageSync('userNickname', e.detail.value || '')
  },

  loadSettings() {
    const fontSize = wx.getStorageSync('fontSize') || 0
    const difficulty = wx.getStorageSync('difficulty') || ''
    const imageFree = wx.getStorageSync('imageFree') || false
    const breakingPush = wx.getStorageSync('breakingPush') || false
    const dailyDigest = wx.getStorageSync('dailyDigest') || false
    const topicAlert = wx.getStorageSync('topicAlert') || false

    this.setData({ fontSize, difficulty, imageFree, breakingPush, dailyDigest, topicAlert })
  },

  loadStats() {
    const favs = wx.getStorageSync('favorites') || []
    this.setData({ favoriteCount: favs.length })

    wx.request({
      url: `${API_BASE}/count`,
      success: (res: any) => {
        this.setData({
          totalArticles: res.data?.total || 0,
          apiStatus: '已连接'
        })
      },
      fail: () => {
        this.setData({ apiStatus: '未连接' })
      }
    })
  },

  cycleFontSize() {
    const next = (this.data.fontSize + 1) % 3
    this.setData({ fontSize: next })
    wx.setStorageSync('fontSize', next)
  },

  cycleDifficulty() {
    const idx = this.data.difficultyLabels.indexOf(this.data.difficulty)
    const next = idx < 0 || idx >= 2 ? 0 : idx + 1
    const val = this.data.difficultyLabels[next]
    this.setData({ difficulty: val })
    wx.setStorageSync('difficulty', val)
  },

  toggleSwitch(e: any) {
    const field = e.currentTarget.dataset.field
    const val = !this.data[field]
    this.setData({ [field]: val })
    wx.setStorageSync(field, val)
  },

  clearCache() {
    wx.showModal({
      title: '清除缓存',
      content: '将清除本地缓存的文章和图片，不会影响收藏和设置。',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('newsCache')
          wx.showToast({ title: '已清除', icon: 'success' })
        }
      }
    })
  },

  copyBaseUrl() {
    wx.setClipboardData({
      data: API_BASE,
      success: () => {
        wx.showToast({ title: '已复制', icon: 'success' })
      }
    })
  }
})
