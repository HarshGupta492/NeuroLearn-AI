'use client'

import { useState, useCallback } from 'react'
import { useRouter } from 'next/navigation'

import api from '@/lib/api'
import WebcamCapture from '@/components/study/WebcamCapture'
import FocusMeter from '@/components/study/FocusMeter'
import { useStudyWebSocket } from '@/lib/use-websocket'           

export default function SessionPage() {
  const router = useRouter()

  const [sessionId, setSessionId] = useState<string>('')

  const [isActive, setIsActive] = useState(false)

  const [focusScore, setFocusScore] =
    useState(0)

  const [postureScore, setPostureScore] =
    useState(0)

  const [frameCount, setFrameCount] =
    useState(0)

  const [loading, setLoading] =
    useState(false)

  const [error, setError] =
    useState('')

  const handleMessage = useCallback(
    (data: any) => {
      if (data.type === 'focus.update') {
        setFocusScore(
          Number(data.focus_score ?? 0)
        )

        setPostureScore(
          Number(data.posture_score ?? 0)
        )
      }
    },
    []
  )

  const { sendFrame } =
    useStudyWebSocket({
      sessionId,
      enabled:
        isActive && sessionId.length > 0,
      onMessage: handleMessage,
    })

  const handleFrame = useCallback(
    (frame: string) => {
      if (!isActive) return

      sendFrame(frame)

      setFrameCount((prev) => prev + 1)
    },
    [sendFrame, isActive]
  )

  async function startSession() {
    try {
      setLoading(true)
      setError('')

      const response =
        await api.post('/sessions/start')

      setSessionId(
        String(response.data.session_id)
      )

      setFrameCount(0)

      setFocusScore(0)

      setPostureScore(0)

      setIsActive(true)
    } catch (err: any) {
      setError(
        err?.response?.data?.detail ||
          'Failed to start session'
      )
    } finally {
      setLoading(false)
    }
  }

  async function endSession() {
    if (!sessionId) return

    try {
      setLoading(true)

      await api.post(
        `/sessions/${sessionId}/end`
      )

      setIsActive(false)

      router.push('/dashboard')
    } catch (err: any) {
      setError(
        err?.response?.data?.detail ||
          'Failed to end session'
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white p-8">
      <h1 className="text-3xl font-bold mb-8">
        Study Session
      </h1>

      {error && (
        <div className="mb-6 rounded-lg bg-red-500/20 border border-red-500 p-3 text-red-300">
          {error}
        </div>
      )}

      <div className="flex flex-col lg:flex-row gap-10">
        <div className="flex flex-col items-center gap-4">
          <WebcamCapture
            onFrame={handleFrame}
            isActive={isActive}
          />

          <div className="text-center">
            <p className="text-gray-400 text-sm">
              Frames Sent
            </p>

            <p className="text-xl font-bold">
              {frameCount}
            </p>
          </div>
        </div>

        <div className="flex flex-col gap-6 items-center">
          <FocusMeter
            score={focusScore}
          />

          <div className="text-center">
            <p className="text-gray-400">
              Posture Score
            </p>

            <p className="text-3xl font-bold">
              {Math.round(
                postureScore
              )}
            </p>
          </div>

          <div className="text-center">
            <p className="text-gray-400">
              Session Status
            </p>

            <p
              className={`font-semibold ${
                isActive
                  ? 'text-green-400'
                  : 'text-red-400'
              }`}
            >
              {isActive
                ? 'Active'
                : 'Inactive'}
            </p>
          </div>
        </div>
      </div>

      <div className="mt-10 flex gap-4">
        {!isActive ? (
          <button
            onClick={startSession}
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-700 disabled:opacity-50 px-6 py-3 rounded-lg font-semibold"
          >
            {loading
              ? 'Starting...'
              : 'Start Session'}
          </button>
        ) : (
          <button
            onClick={endSession}
            disabled={loading}
            className="bg-red-600 hover:bg-red-700 disabled:opacity-50 px-6 py-3 rounded-lg font-semibold"
          >
            {loading
              ? 'Ending...'
              : 'End Session'}
          </button>
        )}
      </div>

      {sessionId && (
        <div className="mt-6 text-xs text-gray-500 break-all">
          Session ID: {sessionId}
        </div>
      )}
    </div>
  )
}