'use client'

import { useEffect, useRef } from 'react'

interface WebcamCaptureProps {
  onFrame: (frame: string) => void
  isActive: boolean
}

export default function WebcamCapture({
  onFrame,
  isActive,
}: WebcamCaptureProps) {
  const videoRef = useRef<HTMLVideoElement>(null)

  const canvasRef =
    useRef<HTMLCanvasElement>(null)

  const streamRef =
    useRef<MediaStream | null>(null)

  const intervalRef =
    useRef<NodeJS.Timeout | null>(null)

  useEffect(() => {
    if (!isActive) {
      stopCamera()
      return
    }

    startCamera()

    return () => {
      stopCamera()
    }
  }, [isActive])

  async function startCamera() {
    try {
      const stream =
        await navigator.mediaDevices.getUserMedia(
          {
            video: true,
            audio: false,
          }
        )

      streamRef.current = stream

      if (videoRef.current) {
        videoRef.current.srcObject = stream
      }

      intervalRef.current = setInterval(() => {
        captureFrame()
      }, 1000)
    } catch (error) {
      console.error(
        'Camera permission denied',
        error
      )
    }
  }

  function stopCamera() {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }

    streamRef.current
      ?.getTracks()
      .forEach((track) => track.stop())

    streamRef.current = null
  }

  function captureFrame() {
    const video = videoRef.current
    const canvas = canvasRef.current

    if (!video || !canvas) return

    if (video.readyState < 2) return

    canvas.width = 320
    canvas.height = 240

    const ctx = canvas.getContext('2d')

    if (!ctx) return

    ctx.drawImage(
      video,
      0,
      0,
      canvas.width,
      canvas.height
    )

    const frame = canvas.toDataURL(
      'image/jpeg',
      0.5
    )

    onFrame(frame)
  }

  return (
    <div className="relative">
      <video
        ref={videoRef}
        autoPlay
        muted
        playsInline
        className="w-64 h-48 rounded-lg bg-black object-cover"
      />

      <canvas
        ref={canvasRef}
        className="hidden"
      />

      {isActive && (
        <div className="absolute top-2 right-2">
          <div className="w-3 h-3 rounded-full bg-red-500 animate-pulse" />
        </div>
      )}
    </div>
  )
}