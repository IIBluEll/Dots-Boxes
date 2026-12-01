using DotsAndBoxes.Gameplay.Audio;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace DotsAndBoxes.UI
{
    [DisallowMultipleComponent]
    public sealed class AudioSettingsUI : MonoBehaviour
    {
        [SerializeField] private Slider _bgmSlider;
        [SerializeField] private Slider _sfxSlider;
        [SerializeField] private TMP_Text _bgmValueTxt;
        [SerializeField] private TMP_Text _sfxValueTxt;

        private AudioProvider _audioProvider;
        private bool _hasChanges;

        private void OnEnable()
        {
            _audioProvider = AudioProvider.Instance;
            bool canAdjust = _audioProvider != null;
            _bgmSlider.interactable = canAdjust;
            _sfxSlider.interactable = canAdjust;
            if ( !canAdjust )
            {
                _bgmValueTxt.text = "–";
                _sfxValueTxt.text = "–";
                return;
            }

            _bgmSlider.SetValueWithoutNotify(_audioProvider.BgmVolume);
            _sfxSlider.SetValueWithoutNotify(_audioProvider.SfxVolume);
            ShowVolume(_bgmValueTxt, _bgmSlider.value);
            ShowVolume(_sfxValueTxt, _sfxSlider.value);
            _bgmSlider.onValueChanged.AddListener(OnBgmVolumeActioned);
            _sfxSlider.onValueChanged.AddListener(OnSfxVolumeActioned);
        }

        private void OnDisable()
        {
            _bgmSlider.onValueChanged.RemoveListener(OnBgmVolumeActioned);
            _sfxSlider.onValueChanged.RemoveListener(OnSfxVolumeActioned);
            if ( _hasChanges && _audioProvider != null )
            {
                _audioProvider.SaveVolumeSettings();
            }

            _hasChanges = false;
            _audioProvider = null;
        }

        private void OnBgmVolumeActioned(float volume)
        {
            _audioProvider.SetBgmVolume(volume);
            ShowVolume(_bgmValueTxt, volume);
            _hasChanges = true;
        }

        private void OnSfxVolumeActioned(float volume)
        {
            _audioProvider.SetSfxVolume(volume);
            ShowVolume(_sfxValueTxt, volume);
            _hasChanges = true;
        }

        private static void ShowVolume(TMP_Text valueTxt, float volume)
        {
            valueTxt.SetText("{0:0}%", Mathf.RoundToInt(volume * 100f));
        }
    }
}
