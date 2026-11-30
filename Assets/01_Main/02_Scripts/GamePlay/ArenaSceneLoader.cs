using UnityEngine;
using UnityEngine.SceneManagement;

namespace DotsAndBoxes.Gameplay
{
    public static class ArenaSceneLoader
    {
        public static AsyncOperation Load_async(string defaultSceneName, string alternateScenePath)
        {
            if (string.IsNullOrEmpty(alternateScenePath))
            {
                return SceneManager.LoadSceneAsync(defaultSceneName);
            }

#if UNITY_EDITOR
            return UnityEditor.SceneManagement.EditorSceneManager.LoadSceneAsyncInPlayMode(alternateScenePath, new LoadSceneParameters(LoadSceneMode.Single));
#else
            return SceneManager.LoadSceneAsync(alternateScenePath);
#endif
        }

        public static void Load(string defaultSceneName, string alternateScenePath)
        {
            if (string.IsNullOrEmpty(alternateScenePath))
            {
                SceneManager.LoadScene(defaultSceneName);
                return;
            }

            Load_async(defaultSceneName, alternateScenePath);
        }
    }
}
