// 照片上传和动画生成组件
class TravelAnimationGenerator {
    constructor() {
        this.photos = [];
        this.currentMusic = null;
        this.animationConfig = {
            duration: 3,
            transition: 1,
            effect: 'fade'
        };
        
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        // 照片上传处理
        const photoUpload = document.getElementById('photoUpload');
        photoUpload.addEventListener('change', (e) => this.handlePhotoUpload(e.target.files));

        // 音乐上传处理
        const musicUpload = document.getElementById('musicUpload');
        musicUpload.addEventListener('change', (e) => this.handleMusicUpload(e.target.files[0]));

        // 音乐搜索按钮处理
        const searchMusicBtn = document.getElementById('searchMusicBtn');
        searchMusicBtn.addEventListener('click', () => this.showMusicSearchDialog());

        // 拖放处理
        const dropZone = document.getElementById('dropZone');
        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.style.borderColor = '#1a73e8';
            dropZone.style.backgroundColor = '#f8f9fa';
        });

        dropZone.addEventListener('dragleave', () => {
            dropZone.style.borderColor = '#ccc';
            dropZone.style.backgroundColor = 'white';
        });

        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.style.borderColor = '#ccc';
            dropZone.style.backgroundColor = 'white';
            this.handlePhotoUpload(e.dataTransfer.files);
        });

        // 动画设置处理
        document.getElementById('duration').addEventListener('change', (e) => {
            this.animationConfig.duration = parseFloat(e.target.value);
        });

        document.getElementById('transition').addEventListener('change', (e) => {
            this.animationConfig.transition = parseFloat(e.target.value);
        });

        document.getElementById('effect').addEventListener('change', (e) => {
            this.animationConfig.effect = e.target.value;
        });

        // 生成按钮处理
        const generateButton = document.getElementById('generateButton');
        generateButton.addEventListener('click', () => this.generateAnimation());

        // 下载按钮处理
        document.getElementById('downloadButton').addEventListener('click', () => {
            this.downloadAnimation();
        });

        // 音乐搜索相关事件
        const searchButton = document.getElementById('searchButton');
        const musicSearchInput = document.getElementById('musicSearchInput');
        if (searchButton && musicSearchInput) {
            searchButton.addEventListener('click', () => this.searchMusic(musicSearchInput.value));
            musicSearchInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    this.searchMusic(musicSearchInput.value);
                }
            });
        }
    }

    handlePhotoUpload(files) {
        if (!files || files.length === 0) return;

        const previewSection = document.getElementById('previewSection');
        const generateButton = document.getElementById('generateButton');
        const emptyText = previewSection.querySelector('.empty-text');
        if (emptyText) {
            emptyText.remove();
        }

        Array.from(files).forEach(file => {
            if (this.isValidImage(file)) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    const photoData = {
                        file: file,
                        url: e.target.result
                    };
                    this.photos.push(photoData);
                    this.addPreviewCard(photoData, previewSection);
                };
                reader.readAsDataURL(file);
            }
        });

        generateButton.disabled = this.photos.length === 0;
    }

    handleMusicUpload(file) {
        if (!file) return;
        
        if (this.isValidAudio(file)) {
            const reader = new FileReader();
            reader.onload = (e) => {
                this.currentMusic = {
                    file: file,
                    url: e.target.result
                };
                this.updateMusicInfo(file.name);
            };
            reader.readAsDataURL(file);
        } else {
            alert('请上传有效的音频文件（MP3、WAV等）');
        }
    }

    addPreviewCard(photoData, container) {
        const card = document.createElement('div');
        card.className = 'preview-image-container';

        const img = document.createElement('img');
        img.src = photoData.url;
        img.alt = photoData.file.name;

        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'delete-btn';
        deleteBtn.innerHTML = '×';
        deleteBtn.onclick = (e) => {
            e.stopPropagation();
            const index = this.photos.indexOf(photoData);
            if (index > -1) {
                this.photos.splice(index, 1);
                card.remove();
                document.getElementById('generateButton').disabled = this.photos.length === 0;
                if (this.photos.length === 0) {
                    container.innerHTML = '<div class="empty-text">请选择照片上传</div>';
                }
            }
        };

        card.appendChild(img);
        card.appendChild(deleteBtn);
        container.appendChild(card);
    }

    isValidImage(file) {
        const validTypes = ['image/jpeg', 'image/png', 'image/gif'];
        return validTypes.includes(file.type);
    }

    isValidAudio(file) {
        const validTypes = ['audio/mpeg', 'audio/wav', 'audio/ogg'];
        return validTypes.includes(file.type);
    }

    updateMusicInfo(filename) {
        const musicInfo = document.getElementById('currentMusicInfo');
        musicInfo.textContent = `当前音乐：${filename}`;
        musicInfo.style.display = 'block';
    }

    showMusicSearchDialog() {
        const dialog = document.getElementById('musicSearchDialog');
        dialog.style.display = 'block';
    }

    async searchMusic(query) {
        if (!query) return;

        const resultsContainer = document.getElementById('musicSearchResults');
        resultsContainer.innerHTML = '<div class="empty-text">搜索中...</div>';

        try {
            // 这里添加实际的音乐搜索API调用
            // 示例数据
            const mockResults = [
                { title: '示例音乐1', artist: '艺术家1', duration: '3:45' },
                { title: '示例音乐2', artist: '艺术家2', duration: '4:20' }
            ];

            this.displayMusicResults(mockResults);
        } catch (error) {
            resultsContainer.innerHTML = '<div class="empty-text">搜索失败，请重试</div>';
        }
    }

    displayMusicResults(results) {
        const resultsContainer = document.getElementById('musicSearchResults');
        resultsContainer.innerHTML = '';

        results.forEach(music => {
            const item = document.createElement('div');
            item.className = 'music-item';
            item.innerHTML = `
                <div class="music-item-info">
                    <div class="music-item-title">${music.title}</div>
                    <div class="music-item-artist">${music.artist}</div>
                </div>
                <div class="music-item-duration">${music.duration}</div>
                <button class="preview-button">试听</button>
                <button class="use-button">使用</button>
            `;
            resultsContainer.appendChild(item);
        });
    }

    async generateAnimation() {
        if (this.photos.length === 0) return;

        const display = document.querySelector('.animation-display');
        display.innerHTML = '<div class="empty-text">正在生成动画...</div>';

        try {
            // 创建视频容器
            const container = document.createElement('div');
            container.style.cssText = 'width: 100%; height: 100%; position: relative;';
            
            // 创建音频元素
            const audio = document.createElement('audio');
            audio.style.display = 'none';
            if (this.currentMusic) {
                audio.src = this.currentMusic.url;
                audio.loop = true;
            }

            // 创建 MediaRecorder
            const stream = display.captureStream(30); // 30fps

            // 添加音频轨道
            if (this.currentMusic) {
                try {
                    const audioContext = new AudioContext();
                    const audioSource = audioContext.createMediaElementSource(audio);
                    const destination = audioContext.createMediaStreamDestination();
                    audioSource.connect(destination);
                    audioSource.connect(audioContext.destination);
                    
                    // 确保音频轨道被正确添加
                    const audioTrack = destination.stream.getAudioTracks()[0];
                    if (audioTrack) {
                        stream.addTrack(audioTrack);
                        console.log('音频轨道已添加');
                    } else {
                        console.warn('未找到音频轨道');
                    }
                } catch (error) {
                    console.error('添加音频轨道失败:', error);
                }
            }

            const mediaRecorder = new MediaRecorder(stream, {
                mimeType: 'video/webm;codecs=vp9,opus', // 添加 opus 音频编码
                videoBitsPerSecond: 2500000, // 2.5Mbps
                audioBitsPerSecond: 128000 // 128kbps
            });

            const chunks = [];
            mediaRecorder.ondataavailable = (e) => {
                if (e.data.size > 0) {
                    chunks.push(e.data);
                    console.log('收到数据块:', e.data.size);
                }
            };

            mediaRecorder.onstop = () => {
                console.log('录制停止，开始生成视频');
                const blob = new Blob(chunks, { type: 'video/webm' });
                const url = URL.createObjectURL(blob);
                
                // 创建下载按钮
                const downloadBtn = document.createElement('button');
                downloadBtn.textContent = '下载视频';
                downloadBtn.style.cssText = 'position: absolute; bottom: 20px; right: 20px; padding: 10px 20px; background: #1890ff; color: white; border: none; border-radius: 4px; cursor: pointer;';
                downloadBtn.onclick = () => {
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'travel-animation.webm';
                    a.click();
                };
                container.appendChild(downloadBtn);
            };

            // 添加图片到容器
            this.photos.forEach((photo, index) => {
                const img = document.createElement('img');
                img.src = photo.url;
                img.style.cssText = `
                    position: absolute;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    object-fit: contain;
                    opacity: ${index === 0 ? 1 : 0};
                    transition: opacity 1s;
                `;
                container.appendChild(img);
            });

            display.innerHTML = '';
            display.appendChild(container);
            display.appendChild(audio);

            // 开始播放音频
            if (this.currentMusic) {
                try {
                    await audio.play();
                    console.log('音频开始播放');
                } catch (error) {
                    console.error('播放音频失败:', error);
                }
            }

            // 开始录制
            mediaRecorder.start(1000); // 每秒保存一次数据
            console.log('开始录制');

            // 简单的轮播效果
            let currentIndex = 0;
            const interval = setInterval(() => {
                const images = container.querySelectorAll('img');
                images[currentIndex].style.opacity = 0;
                currentIndex = (currentIndex + 1) % images.length;
                images[currentIndex].style.opacity = 1;
            }, 3000);

            // 录制 30 秒后停止
            setTimeout(() => {
                console.log('录制时间到，准备停止');
                clearInterval(interval);
                mediaRecorder.stop();
                if (this.currentMusic) {
                    audio.pause();
                }
            }, 30000);

        } catch (error) {
            console.error('生成动画失败:', error);
            display.innerHTML = '<div class="empty-text">生成动画失败，请重试</div>';
        }
    }

    async downloadAnimation() {
        // 这里可以添加下载动画的逻辑
        alert('动画下载功能即将推出！');
    }
}

// 初始化应用
document.addEventListener('DOMContentLoaded', () => {
    new TravelAnimationGenerator();
}); 