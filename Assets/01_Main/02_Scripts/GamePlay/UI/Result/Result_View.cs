using DotsAndBoxes.Shared;
using HM.CodeBase;
using System;
using TMPro;
using UnityEngine;
using UnityEngine.Serialization;
using UnityEngine.UI;

namespace DotsAndBoxes.Gameplay
{
    [DisallowMultipleComponent]
    public sealed class Result_View : AView
    {
        [Header("Root")]
        [SerializeField] private GameObject _resultPopupObj;

        [Space(5f), Header("Texts")]
        [SerializeField] private TMP_Text _resultTxt;
        [SerializeField] private TMP_Text _finalScoreTxt;
        [SerializeField] private GameObject _scoreCardsObj;
        [SerializeField] private TMP_Text _localResultScoreTxt;
        [SerializeField] private TMP_Text _opponentResultScoreTxt;
        [SerializeField] private TMP_Text _localResultNameTxt;
        [SerializeField] private TMP_Text _opponentResultNameTxt;

        [Space(5f), Header("Result Image")]
        [SerializeField] private Image _resultImg;
        [SerializeField] private Sprite _winSprite;
        [SerializeField] private Sprite _loseSprite;
        [SerializeField] private Sprite _drawSprite;

        [Space(5f), Header("Buttons")]
        [SerializeField] private Button _lobbyBtn;

        [Space(5f), Header("Colors")]
        [FormerlySerializedAs("_playerOneResultColor")]
        [SerializeField] private Color _winResultColor = new Color(1f, 0.72f, 0.12f, 1f);
        [FormerlySerializedAs("_playerTwoResultColor")]
        [SerializeField] private Color _loseResultColor = new Color(1f, 0.3f, 0.25f, 1f);
        [SerializeField] private Color _drawResultColor = Color.white;

        public event Action LobbyRequested;

        public override void Open()
        {
            _resultPopupObj.SetActive(true);
        }

        public override void Close()
        {
            _resultPopupObj.SetActive(false);
        }

        private void Awake()
        {
            if ( !ValidateReferences() )
            {
                enabled = false;
                return;
            }

            _lobbyBtn.onClick.AddListener(OnLobbyButtonClicked);
        }

        private void OnDestroy()
        {
            if ( _lobbyBtn != null )
            {
                _lobbyBtn.onClick.RemoveListener(OnLobbyButtonClicked);
            }
        }

        public override void Clear()
        {
            _resultTxt.text = string.Empty;
            _finalScoreTxt.text = string.Empty;
            ShowScoreCards(false);
            ShowResultImage(null);
        }

        public void ShowPlayerNames(string localDisplayName, string opponentDisplayName)
        {
            if ( _localResultNameTxt != null )
            {
                _localResultNameTxt.text = localDisplayName;
            }

            if ( _opponentResultNameTxt != null )
            {
                _opponentResultNameTxt.text = opponentDisplayName;
            }
        }

        public void ShowResult(
            LOCAL_GAME_RESULT_ENUM localGameResult ,
            int localPlayerScore ,
            int opponentScore)
        {
            switch ( localGameResult )
            {
                case LOCAL_GAME_RESULT_ENUM.WIN:
                    _resultTxt.text = "승리!";
                    _resultTxt.color = _winResultColor;
                    ShowResultImage(_winSprite);
                    break;

                case LOCAL_GAME_RESULT_ENUM.LOSE:
                    _resultTxt.text = "패배";
                    _resultTxt.color = _loseResultColor;
                    ShowResultImage(_loseSprite);
                    break;

                case LOCAL_GAME_RESULT_ENUM.DRAW:
                    _resultTxt.text = "무승부";
                    _resultTxt.color = _drawResultColor;
                    ShowResultImage(_drawSprite);
                    break;

                default:
                    throw new ArgumentOutOfRangeException(nameof(localGameResult) , localGameResult , "표시할 수 없는 게임 결과입니다.");
            }

            ShowScores(localPlayerScore, opponentScore);
        }

        public void ShowSharedLocalResult(
            GAME_RESULT_ENUM gameResult ,
            int playerOneScore ,
            int playerTwoScore)
        {
            switch ( gameResult )
            {
                case GAME_RESULT_ENUM.PLAYER_ONE_WIN:
                    _resultTxt.text = "플레이어 1 승리!";
                    _resultTxt.color = _winResultColor;
                    ShowResultImage(_winSprite);
                    break;

                case GAME_RESULT_ENUM.PLAYER_TWO_WIN:
                    _resultTxt.text = "플레이어 2 승리!";
                    _resultTxt.color = _winResultColor;
                    ShowResultImage(_winSprite);
                    break;

                case GAME_RESULT_ENUM.DRAW:
                    _resultTxt.text = "무승부";
                    _resultTxt.color = _drawResultColor;
                    ShowResultImage(_drawSprite);
                    break;

                default:
                    throw new ArgumentOutOfRangeException(nameof(gameResult) , gameResult , "표시할 수 없는 게임 결과입니다.");
            }

            ShowScores(playerOneScore, playerTwoScore);
        }

        public void ShowMessage(string title , string message)
        {
            ShowScoreCards(false);
            ShowResultImage(null);
            _resultTxt.text = string.IsNullOrWhiteSpace(title) ? "NOTICE" : title;
            _resultTxt.color = _drawResultColor;
            _finalScoreTxt.text = string.IsNullOrWhiteSpace(message) ? "확인 후 Lobby로 이동해 주세요." : message;
        }

        private void ShowScores(int localScore, int opponentScore)
        {
            if (_scoreCardsObj == null || _localResultScoreTxt == null || _opponentResultScoreTxt == null)
            {
                _finalScoreTxt.text = $"{localScore} : {opponentScore}";
                return;
            }

            _localResultScoreTxt.text = localScore.ToString();
            _opponentResultScoreTxt.text = opponentScore.ToString();
            ShowScoreCards(true);
        }

        private void ShowScoreCards(bool visible)
        {
            if (_scoreCardsObj != null)
            {
                _scoreCardsObj.SetActive(visible);
                _finalScoreTxt.gameObject.SetActive(!visible);
            }
        }

        private void OnLobbyButtonClicked()
        {
            LobbyRequested?.Invoke();
        }

        private void ShowResultImage(Sprite resultSprite)
        {
            if ( _resultImg == null )
            {
                return;
            }

            _resultImg.sprite = resultSprite;
            _resultImg.gameObject.SetActive(resultSprite != null);
        }

        private bool ValidateReferences()
        {
            bool isValid = _resultPopupObj != null &&
               _resultTxt != null &&
               _finalScoreTxt != null &&
               _lobbyBtn != null;

            if ( !isValid )
            {
                Debug.LogError("Result_View의 참조가 설정되지 않았습니다." , this);
            }

            return isValid;
        }
    }
}
