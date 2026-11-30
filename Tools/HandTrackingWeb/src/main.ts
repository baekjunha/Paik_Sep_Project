import './style.css'
import {
  DrawingUtils,
  FilesetResolver,
  PoseLandmarker,
} from '@mediapipe/tasks-vision'

document.querySelector<HTMLDivElement>('#app')!.innerHTML = `
  <main>
    <h1>MediaPipe Pose Video Test</h1>
    <p id="status">전신 추적 모델을 불러오는 중...</p>

    <label class="file-button">
      전신 MP4 선택
      <input id="video-input" type="file" accept="video/*" />
    </label>

    <div id="video-stage" class="video-stage" hidden>
      <video id="source-video" controls playsinline></video>
      <canvas id="output-canvas"></canvas>
    </div>
  </main>
`

const status =
  document.querySelector<HTMLParagraphElement>('#status')!
const videoInput =
  document.querySelector<HTMLInputElement>('#video-input')!
const videoStage =
  document.querySelector<HTMLDivElement>('#video-stage')!
const video =
  document.querySelector<HTMLVideoElement>('#source-video')!
const canvas =
  document.querySelector<HTMLCanvasElement>('#output-canvas')!
const context = canvas.getContext('2d')!

let poseLandmarker: PoseLandmarker | null = null
let animationFrameId: number | null = null
let lastVideoTime = -1
let currentVideoUrl: string | null = null

async function initializeMediaPipe() {
  try {
    const vision = await FilesetResolver.forVisionTasks('/wasm')

    poseLandmarker = await PoseLandmarker.createFromOptions(vision, {
      baseOptions: {
        modelAssetPath: '/models/pose_landmarker_lite.task',
      },
      runningMode: 'VIDEO',
      numPoses: 1,
      minPoseDetectionConfidence: 0.5,
      minPosePresenceConfidence: 0.5,
      minTrackingConfidence: 0.5,
      outputSegmentationMasks: false,
    })

    status.textContent =
      '준비 완료. 전신이 보이는 MP4 영상을 선택하세요.'
  } catch (error) {
    console.error(error)
    status.textContent =
      'Pose Landmarker 초기화 실패. 브라우저 콘솔을 확인하세요.'
  }
}

function drawPose() {
  if (!poseLandmarker) {
    status.textContent = '아직 전신 추적 모델이 준비되지 않았습니다.'
    return
  }

  if (video.currentTime === lastVideoTime) {
    return
  }

  lastVideoTime = video.currentTime

  const result = poseLandmarker.detectForVideo(
    video,
    performance.now(),
  )

  context.clearRect(0, 0, canvas.width, canvas.height)

  const drawingUtils = new DrawingUtils(context)

  for (const landmarks of result.landmarks) {
    drawingUtils.drawConnectors(
      landmarks,
      PoseLandmarker.POSE_CONNECTIONS,
      {
        color: '#00ffc8',
        lineWidth: 4,
      },
    )

    drawingUtils.drawLandmarks(landmarks, {
      color: '#ff3cac',
      fillColor: '#ffffff',
      lineWidth: 2,
      radius: 5,
    })
  }

  if (result.landmarks.length === 0) {
    status.textContent =
      '사람을 찾지 못했습니다. 전신이 화면 안에 들어오는 영상을 사용하세요.'
    return
  }

  const pose = result.landmarks[0]
  const leftWrist = pose[15]
  const rightWrist = pose[16]

  status.textContent =
    `전신 감지 | ` +
    `왼손목 X ${leftWrist.x.toFixed(3)}, Y ${leftWrist.y.toFixed(3)} | ` +
    `오른손목 X ${rightWrist.x.toFixed(3)}, Y ${rightWrist.y.toFixed(3)}`
}

function trackingLoop() {
  if (video.paused || video.ended) {
    animationFrameId = null
    return
  }

  drawPose()
  animationFrameId = requestAnimationFrame(trackingLoop)
}

videoInput.addEventListener('change', () => {
  const file = videoInput.files?.[0]

  if (!file) {
    return
  }

  if (currentVideoUrl) {
    URL.revokeObjectURL(currentVideoUrl)
  }

  currentVideoUrl = URL.createObjectURL(file)
  video.src = currentVideoUrl
  videoStage.hidden = false
  lastVideoTime = -1

  status.textContent =
    '영상이 준비되면 재생 버튼을 누르세요.'
})

video.addEventListener('loadedmetadata', () => {
  canvas.width = video.videoWidth
  canvas.height = video.videoHeight
})

video.addEventListener('play', () => {
  if (animationFrameId !== null) {
    cancelAnimationFrame(animationFrameId)
  }

  trackingLoop()
})

video.addEventListener('seeked', () => {
  lastVideoTime = -1

  if (video.paused) {
    drawPose()
  }
})

window.addEventListener('beforeunload', () => {
  if (currentVideoUrl) {
    URL.revokeObjectURL(currentVideoUrl)
  }
})

initializeMediaPipe()