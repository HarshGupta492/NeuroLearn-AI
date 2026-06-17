# app/websocket/manager.py

from fastapi import WebSocket
from typing import Dict, List


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[
            str,
            List[WebSocket]
        ] = {}

    async def connect(
        self,
        websocket: WebSocket,
        session_id: str,
    ):
        await websocket.accept()

        if (
            session_id
            not in self.active_connections
        ):
            self.active_connections[
                session_id
            ] = []

        self.active_connections[
            session_id
        ].append(websocket)

        print(
            f"Client connected to "
            f"session {session_id}. "
            f"Total: "
            f"{len(self.active_connections[session_id])}"
        )

    def disconnect(
        self,
        websocket: WebSocket,
        session_id: str,
    ):
        if (
            session_id
            in self.active_connections
        ):
            if (
                websocket
                in self.active_connections[
                    session_id
                ]
            ):
                self.active_connections[
                    session_id
                ].remove(websocket)

            if not self.active_connections[
                session_id
            ]:
                del self.active_connections[
                    session_id
                ]

        print(
            f"Client disconnected from "
            f"session {session_id}"
        )

    async def send_to_session(
        self,
        session_id: str,
        message: dict,
    ):
        if (
            session_id
            not in self.active_connections
        ):
            return

        dead_connections = []

        for websocket in list(
            self.active_connections[
                session_id
            ]
        ):
            try:
                await websocket.send_json(
                    message
                )

            except Exception:
                dead_connections.append(
                    websocket
                )

        for websocket in dead_connections:
            if (
                websocket
                in self.active_connections[
                    session_id
                ]
            ):
                self.active_connections[
                    session_id
                ].remove(websocket)

        if (
            session_id
            in self.active_connections
            and not self.active_connections[
                session_id
            ]
        ):
            del self.active_connections[
                session_id
            ]


manager = ConnectionManager()