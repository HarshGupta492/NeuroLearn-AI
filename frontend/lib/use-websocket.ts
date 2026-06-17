'use client'

import {
  useEffect,
  useRef,
  useState,
  useCallback,
} from 'react'

interface WebSocketOptions {
  sessionId: string
  enabled: boolean
  onMessage: (data: any) => void
}

export function useStudyWebSocket({
  sessionId,
  enabled,
  onMessage,
}: WebSocketOptions) {
  const wsRef = useRef<WebSocket | null>(null)

  const reconnectTimeoutRef =
    useRef<NodeJS.Timeout | null>(null)

  const heartbeatRef =
    useRef<NodeJS.Timeout | null>(null)

  const shouldReconnect =
    useRef(true)

  const [isConnected, setIsConnected] =
    useState(false)

  const connect = useCallback(() => {
    if (!enabled || !sessionId) return

    const token =
      localStorage.getItem(
        'access_token'
      )

    if (!token) {
      console.error(
        'No access token found'
      )
      return
    }

    const apiUrl =
      process.env
        .NEXT_PUBLIC_API_URL ||
      'http://localhost:8000'

    const wsBaseUrl = apiUrl.replace(
      /^http/,
      'ws'
    )

    const wsUrl =
      `${wsBaseUrl}/ws/${sessionId}` +
      `?token=${token}`

    const socket = new WebSocket(
      wsUrl
    )

    wsRef.current = socket

    socket.onopen = () => {
      console.log(
        '✅ WebSocket connected'
      )

      setIsConnected(true)

      if (heartbeatRef.current) {
        clearInterval(
          heartbeatRef.current
        )
      }

      heartbeatRef.current =
        setInterval(() => {
          if (
            socket.readyState ===
            WebSocket.OPEN
          ) {
            socket.send(
              JSON.stringify({
                type: 'session.ping',
              })
            )
          }
        }, 10000)
    }

    socket.onmessage = (
      event
    ) => {
      try {
        const data = JSON.parse(
          event.data
        )

        onMessage(data)
      } catch (error) {
        console.error(
          'Invalid websocket message',
          error
        )
      }
    }

    socket.onerror = (
      error
    ) => {
      console.error(
        'WebSocket error',
        error
      )
    }

    socket.onclose = () => {
      console.log(
        '❌ WebSocket disconnected'
      )

      setIsConnected(false)

      if (heartbeatRef.current) {
        clearInterval(
          heartbeatRef.current
        )
      }

      if (
        !shouldReconnect.current
      ) {
        return
      }

      reconnectTimeoutRef.current =
        setTimeout(() => {
          console.log(
            '🔄 Reconnecting...'
          )

          connect()
        }, 3000)
    }
  }, [
    sessionId,
    enabled,
    onMessage,
  ])

  useEffect(() => {
    shouldReconnect.current =
      true

    connect()

    return () => {
      shouldReconnect.current =
        false

      setIsConnected(false)

      if (heartbeatRef.current) {
        clearInterval(
          heartbeatRef.current
        )
      }

      if (
        reconnectTimeoutRef.current
      ) {
        clearTimeout(
          reconnectTimeoutRef.current
        )
      }

      wsRef.current?.close()
    }
  }, [connect])

  const sendFrame = useCallback(
    (frame: string) => {
      if (
        wsRef.current &&
        wsRef.current
          .readyState ===
          WebSocket.OPEN
      ) {
        wsRef.current.send(
          JSON.stringify({
            type: 'session.frame',
            frame,
            timestamp:
              new Date().toISOString(),
          })
        )
      }
    },
    []
  )

  const sendMessage =
    useCallback(
      (payload: any) => {
        if (
          wsRef.current &&
          wsRef.current
            .readyState ===
            WebSocket.OPEN
        ) {
          wsRef.current.send(
            JSON.stringify(
              payload
            )
          )
        }
      },
      []
    )

  return {
    sendFrame,
    sendMessage,
    isConnected,
  }
}