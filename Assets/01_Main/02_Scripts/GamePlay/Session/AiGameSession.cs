using DotsAndBoxes.Shared;
using System;
using System.Threading;
using System.Threading.Tasks;
using UnityEngine;
using Random = System.Random;

namespace DotsAndBoxes.Gameplay
{
    public sealed class AiGameSession : IGameSession
    {
        private static readonly TimeSpan MOVE_DELAY = TimeSpan.FromMilliseconds(500);

        private readonly LocalGameSession SESSION = new LocalGameSession();
        private readonly CancellationTokenSource LIFETIME = new CancellationTokenSource();
        private readonly Random RANDOM = new Random();

        public event Action<MatchSnapshot> SnapshotChanged
        {
            add => SESSION.SnapshotChanged += value;
            remove => SESSION.SnapshotChanged -= value;
        }

        public event Action<GAME_SESSION_CONNECTION_STATE_ENUM> ConnectionStateChanged
        {
            add => SESSION.ConnectionStateChanged += value;
            remove => SESSION.ConnectionStateChanged -= value;
        }

        public event Action<OpponentPreviewUpdate> OpponentPreviewChanged
        {
            add => SESSION.OpponentPreviewChanged += value;
            remove => SESSION.OpponentPreviewChanged -= value;
        }

        public Guid MatchId => SESSION.MatchId;
        public PLAYER_INDEX_ENUM LocalPlayerIndex => PLAYER_INDEX_ENUM.PLAYER_ONE;
        public GAME_SESSION_CONNECTION_STATE_ENUM ConnectionState => SESSION.ConnectionState;
        public bool CanConfirmCurrentTurn => CanPlay && CurrentSnapshot.CurrentPlayerIndex == LocalPlayerIndex;
        public bool HasPendingConfirm => SESSION.HasPendingConfirm;
        public int PendingConfirmEdgeId => SESSION.PendingConfirmEdgeId;
        public bool HasSnapshot => SESSION.HasSnapshot;
        public MatchSnapshot CurrentSnapshot => SESSION.CurrentSnapshot;

        private bool CanPlay => !LIFETIME.IsCancellationRequested && SESSION.CanConfirmCurrentTurn;

        public Task Start_async(CancellationToken cancellationToken = default) => SESSION.Start_async(cancellationToken);

        public Task Ready_async(CancellationToken cancellationToken = default) => SESSION.Ready_async(cancellationToken);

        public Task<MatchSnapshot> RequestSync_async(CancellationToken cancellationToken = default) => SESSION.RequestSync_async(cancellationToken);

        public Task<MatchSnapshot> Leave_async(CancellationToken cancellationToken = default)
        {
            if ( cancellationToken.IsCancellationRequested )
            {
                return Task.FromCanceled<MatchSnapshot>(cancellationToken);
            }

            LIFETIME.Cancel();
            return SESSION.Leave_async(cancellationToken);
        }

        public Task<MATCH_COMMAND_ERROR_ENUM> SetPreviewEdge_async(int edgeId, CancellationToken cancellationToken = default)
        {
            if ( cancellationToken.IsCancellationRequested )
            {
                return Task.FromCanceled<MATCH_COMMAND_ERROR_ENUM>(cancellationToken);
            }

            MATCH_COMMAND_ERROR_ENUM error = GetPlayerMoveError();
            return error == MATCH_COMMAND_ERROR_ENUM.NONE
                ? SESSION.SetPreviewEdge_async(edgeId, cancellationToken)
                : Task.FromResult(error);
        }

        public async Task<ConfirmEdgeResponse> ConfirmEdge_async(int edgeId, CancellationToken cancellationToken = default)
        {
            cancellationToken.ThrowIfCancellationRequested();

            MATCH_COMMAND_ERROR_ENUM error = GetPlayerMoveError();
            if ( error != MATCH_COMMAND_ERROR_ENUM.NONE )
            {
                return new ConfirmEdgeResponse
                {
                    RequestId = Guid.NewGuid(),
                    Error = error,
                    Snapshot = HasSnapshot ? CurrentSnapshot : null
                };
            }

            ConfirmEdgeResponse response = await SESSION.ConfirmEdge_async(edgeId, cancellationToken);
            if ( response.IsAccepted && CanPlay && IsAiTurn(response.Snapshot) )
            {
                _ = PlayAiTurn_async(response.Snapshot, LIFETIME.Token);
            }

            return response;
        }

        public void Dispose()
        {
            if ( !LIFETIME.IsCancellationRequested )
            {
                LIFETIME.Cancel();
            }

            SESSION.Dispose();
            LIFETIME.Dispose();
        }

        private MATCH_COMMAND_ERROR_ENUM GetPlayerMoveError()
        {
            if ( !CanPlay )
            {
                return MATCH_COMMAND_ERROR_ENUM.MATCH_NOT_ACTIVE;
            }

            return CurrentSnapshot.CurrentPlayerIndex == LocalPlayerIndex
                ? MATCH_COMMAND_ERROR_ENUM.NONE
                : MATCH_COMMAND_ERROR_ENUM.NOT_YOUR_TURN;
        }

        private static bool IsAiTurn(MatchSnapshot snapshot)
        {
            return snapshot.MatchState == SERVER_MATCH_STATE_ENUM.ACTIVE &&
                snapshot.CurrentPlayerIndex == PLAYER_INDEX_ENUM.PLAYER_TWO;
        }

        private async Task PlayAiTurn_async(MatchSnapshot snapshot, CancellationToken cancellationToken)
        {
            try
            {
                while ( IsAiTurn(snapshot) )
                {
                    await Task.Delay(MOVE_DELAY, cancellationToken);
                    cancellationToken.ThrowIfCancellationRequested();

                    int edgeId = AiMoveSelector.SelectEdge(snapshot, RANDOM);
                    if ( edgeId < 0 )
                    {
                        return;
                    }

                    ConfirmEdgeResponse response = await SESSION.ConfirmEdge_async(edgeId, cancellationToken);
                    if ( !response.IsAccepted )
                    {
                        return;
                    }

                    snapshot = response.Snapshot;
                }
            }
            catch ( OperationCanceledException ) when ( cancellationToken.IsCancellationRequested )
            {
                // 경기에서 나가면 예약된 AI 수를 취소합니다.
            }
            catch ( Exception exception )
            {
                Debug.LogException(exception);
            }
        }
    }
}
