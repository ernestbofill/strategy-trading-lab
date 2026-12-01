using Microsoft.EntityFrameworkCore;

namespace StrategyTradingLab.Api.Data;

public static class StrategyLocks
{
    /// <summary>
    /// Locks the user's strategy's row until the transaction ends; false when it isn't theirs. Saves of its list or settings, and a
    /// template version's move of its settings, then go one after the other, each reading what the one before committed.
    /// </summary>
    public static async Task<bool> LockStrategyAsync(this AppDbContext db, Guid id, Guid userId, CancellationToken cancellationToken) =>
        (await db.Database.SqlQuery<Guid>($"""SELECT id AS "Value" FROM strategies WHERE id = {id} AND user_id = {userId} FOR NO KEY UPDATE""")
            .ToListAsync(cancellationToken)).Count > 0;
}
