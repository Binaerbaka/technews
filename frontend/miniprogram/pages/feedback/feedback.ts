const TYPES = ['Bug 反馈', '建议反馈', '其他'] as const

Page({

  data: {
    typeIndex: 0,
    types: TYPES,
    description: '',
    contact: '',
    images: [] as string[],
    submitting: false,
  },

  switchType(e: any) {
    this.setData({ typeIndex: e.currentTarget.dataset.index })
  },

  onDescInput(e: any) {
    this.setData({ description: e.detail.value })
  },

  onDescBlur(e: any) {
    this.setData({ description: e.detail.value || '' })
  },

  onContactInput(e: any) {
    this.setData({ contact: e.detail.value })
  },

  chooseImage() {
    const remain = 3 - this.data.images.length
    if (remain <= 0) {
      wx.showToast({ title: '最多上传 3 张', icon: 'none' })
      return
    }
    wx.chooseMedia({
      count: remain,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const paths = res.tempFiles.map(f => f.tempFilePath)
        this.setData({ images: [...this.data.images, ...paths] })
      }
    })
  },

  previewImage(e: any) {
    wx.previewImage({
      current: e.currentTarget.dataset.src,
      urls: this.data.images
    })
  },

  removeImage(e: any) {
    const idx = e.currentTarget.dataset.index
    const images = [...this.data.images]
    images.splice(idx, 1)
    this.setData({ images })
  },

  buildContent(): string {
    const t = TYPES[this.data.typeIndex]
    const desc = this.data.description.trim()

    if (t === '其他') {
      return [
        'TechNews 编者：',
        '    你好，以下是我的反馈',
        '',
        desc,
        '',
        '谢谢！'
      ].join('\n')
    }

    return `[${t}]\n${desc}`
  },

  submit() {
    const desc = this.data.description.trim()
    if (!desc) {
      wx.showToast({ title: '请填写反馈内容', icon: 'none' })
      return
    }

    this.setData({ submitting: true })

    const content = this.buildContent()
    const payload = {
      type: TYPES[this.data.typeIndex],
      content,
      contact: this.data.contact.trim(),
      images: this.data.images,
    }

    console.log('反馈提交:', payload)

    wx.showToast({ title: '感谢反馈！', icon: 'success' })

    setTimeout(() => {
      wx.navigateBack()
    }, 1200)
  }
})
