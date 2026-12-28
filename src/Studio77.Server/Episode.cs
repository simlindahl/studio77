using System.Text.Json;
using System.Text.Json.Serialization;
using Studio77.Domain;

namespace Studio77.Server;

public sealed record Question(QuestionKind Kind, int Answer, string Prompt, string Explanation,
    string[]? Options = null, string? Image = null);

public static class Episode
{
    public static Question[] Load(bool smoke) => Read(smoke ? "smoke.json" : "pilot.json");

    public static Question[] LoadEncore() => Read("encore.json");

    private static Question[] Read(string file)
    {
        var path = Path.Combine(AppContext.BaseDirectory, "Episodes", file);
        using var stream = File.OpenRead(path);
        var settings = new JsonSerializerOptions(JsonSerializerDefaults.Web)
        {
            Converters = { new JsonStringEnumConverter<QuestionKind>(allowIntegerValues: false) },
            RespectRequiredConstructorParameters = true,
            RespectNullableAnnotations = true
        };

        var questions = JsonSerializer.Deserialize<Question[]>(stream, settings);
        Validate(questions);
        return questions;
    }

    public static void Validate([System.Diagnostics.CodeAnalysis.NotNull] Question[]? questions)
    {
        if (questions is not [.., { Kind: QuestionKind.Final }])
        {
            throw new InvalidDataException("A show must end with a final question.");
        }

        for (var index = 0; index < questions.Length; index++)
        {
            var question = questions[index];
            if (question is null || !Enum.IsDefined(question.Kind) ||
                string.IsNullOrWhiteSpace(question.Prompt) || string.IsNullOrWhiteSpace(question.Explanation))
            {
                throw new InvalidDataException($"Invalid question at position {index + 1}.");
            }

            if (question.Kind == QuestionKind.Final && index != questions.Length - 1)
            {
                throw new InvalidDataException("Only the last question may be a final.");
            }

            if (question.Kind != QuestionKind.Picture)
            {
                continue;
            }

            var options = question.Options;
            if (options is not { Length: 4 } || options.Any(string.IsNullOrWhiteSpace) ||
                options.Select(option => option.Trim()).Distinct(StringComparer.OrdinalIgnoreCase).Count() != 4 ||
                string.IsNullOrWhiteSpace(question.Image) || question.Answer is < 0 or > 3)
            {
                throw new InvalidDataException($"Invalid picture question: {question.Prompt}");
            }
        }
    }
}
