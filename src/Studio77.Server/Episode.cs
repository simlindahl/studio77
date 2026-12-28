using System.Text.Json;
using System.Text.Json.Serialization;
using Studio77.Domain;

namespace Studio77.Server;

public sealed record Question(QuestionKind Kind, int Answer, string Prompt, string Explanation,
    string[]? Options = null, string? Image = null);

public static class Episode
{
    public static Question[] Load(bool smoke)
    {
        var path = Path.Combine(AppContext.BaseDirectory, "Episodes", smoke ? "smoke.json" : "pilot.json");
        using var stream = File.OpenRead(path);
        var settings = new JsonSerializerOptions(JsonSerializerDefaults.Web)
        {
            Converters = { new JsonStringEnumConverter<QuestionKind>() },
            RespectRequiredConstructorParameters = true,
            RespectNullableAnnotations = true
        };

        var questions = JsonSerializer.Deserialize<Question[]>(stream, settings);
        if (questions is not [.., { Kind: QuestionKind.Final }])
        {
            throw new InvalidDataException("A show must end with a final question.");
        }

        foreach (var question in questions.Where(q => q.Kind == QuestionKind.Picture))
        {
            if (question.Options?.Length != 4 || question.Image is null || question.Answer is < 0 or > 3)
            {
                throw new InvalidDataException($"Invalid picture question: {question.Prompt}");
            }
        }

        return questions;
    }
}
