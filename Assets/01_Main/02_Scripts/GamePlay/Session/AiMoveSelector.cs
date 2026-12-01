using DotsAndBoxes.Shared;
using System;

namespace DotsAndBoxes.Gameplay
{
    internal static class AiMoveSelector
    {
        public static int SelectEdge(MatchSnapshot snapshot, Random random)
        {
            int[] confirmedEdgesByBox = CountConfirmedEdgesByBox(snapshot);
            int[] bestEdgeIds = new int[BoardTopology.EDGE_COUNT];
            int bestEdgeCount = 0;
            int bestScore = int.MinValue;

            for ( int edgeId = 0; edgeId < BoardTopology.EDGE_COUNT; edgeId++ )
            {
                if ( snapshot.EdgeOwners[edgeId] != PLAYER_INDEX_ENUM.NONE )
                {
                    continue;
                }

                AdjacentBoxIDs adjacentBoxes = BoardTopology.GetAdjacentBoxIDs(edgeId);
                int firstBoxEdges = confirmedEdgesByBox[adjacentBoxes.FirstBoxId];
                int secondBoxEdges = adjacentBoxes.Count == 2 ? confirmedEdgesByBox[adjacentBoxes.SecondBoxId] : 0;
                int boxesCompleted = (firstBoxEdges == 3 ? 1 : 0) + (secondBoxEdges == 3 ? 1 : 0);
                int boxesOffered = (firstBoxEdges == 2 ? 1 : 0) + (secondBoxEdges == 2 ? 1 : 0);
                int score = boxesCompleted > 0 ? boxesCompleted : -boxesOffered;

                if ( score > bestScore )
                {
                    bestScore = score;
                    bestEdgeCount = 0;
                }

                if ( score == bestScore )
                {
                    bestEdgeIds[bestEdgeCount++] = edgeId;
                }
            }

            return bestEdgeCount > 0 ? bestEdgeIds[random.Next(bestEdgeCount)] : -1;
        }

        private static int[] CountConfirmedEdgesByBox(MatchSnapshot snapshot)
        {
            int[] confirmedEdgesByBox = new int[BoardTopology.BOX_COUNT];

            for ( int edgeId = 0; edgeId < BoardTopology.EDGE_COUNT; edgeId++ )
            {
                if ( snapshot.EdgeOwners[edgeId] == PLAYER_INDEX_ENUM.NONE )
                {
                    continue;
                }

                AdjacentBoxIDs adjacentBoxes = BoardTopology.GetAdjacentBoxIDs(edgeId);
                confirmedEdgesByBox[adjacentBoxes.FirstBoxId]++;

                if ( adjacentBoxes.Count == 2 )
                {
                    confirmedEdgesByBox[adjacentBoxes.SecondBoxId]++;
                }
            }

            return confirmedEdgesByBox;
        }
    }
}
