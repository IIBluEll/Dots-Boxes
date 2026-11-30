using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace DotsAndBoxes.UI
{
    public sealed class NeonMatchClock : MonoBehaviour
    {
        [SerializeField] private RectTransform _ringRectTrans;
        [SerializeField] private TMP_Text _elapsedTxt;
        [SerializeField] private Button _cancelBtn;

        private float _startedAt;
        private int _lastSecond;

        public void OnBackActioned()
        {
            if (_cancelBtn.interactable)
            {
                _cancelBtn.onClick.Invoke();
            }
        }

        private void OnEnable()
        {
            _startedAt = Time.unscaledTime;
            _lastSecond = -1;
            Update();
        }

        private void Update()
        {
            float elapsed = Time.unscaledTime - _startedAt;
            _ringRectTrans.localEulerAngles = new Vector3(0f, 0f, -elapsed * 55f);

            int seconds = Mathf.FloorToInt(elapsed);
            if (seconds == _lastSecond)
            {
                return;
            }

            _lastSecond = seconds;
            _elapsedTxt.text = $"{seconds / 60:00}:{seconds % 60:00}";
        }
    }
}
