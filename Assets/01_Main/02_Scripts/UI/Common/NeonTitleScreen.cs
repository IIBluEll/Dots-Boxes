using DotsAndBoxes.Gameplay;
using UnityEngine;
using UnityEngine.UI;

namespace DotsAndBoxes.UI
{
    public sealed class NeonTitleScreen : MonoBehaviour
    {
        [SerializeField] private Button _playBtn;
        [SerializeField] private string _lobbyScenePath;

        public void OnPlayActioned()
        {
            _playBtn.interactable = false;
            ArenaSceneLoader.Load("Lobby", _lobbyScenePath);
        }
    }
}
